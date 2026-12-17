#!/usr/bin/env python3
"""Deepgram word timing and speaker evidence for ingest and audits. Fail closed."""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

GROQ_MODEL = "whisper-large-v3"
MLX_MODEL = "mlx-community/whisper-large-v3-mlx"
class AsrUnavailable(RuntimeError):
    """No transcription engine could produce a result. Gates must go UNKNOWN, not PASS."""


def api_key(name: str, config_path: str | None = None) -> str | None:
    """Toolkit credentials only; no personal shell/profile or backup-key fallback."""
    import json
    root = Path(os.environ.get('ACQ_EDIT_CREDENTIALS_HOME') or os.environ.get('ACQ_EDIT_HOME') or Path.home()/'.config/acq-edit')
    file = root/'credentials.json'
    if file.exists() or file.is_symlink():
        if file.is_symlink() or file.stat().st_uid != os.getuid() or file.stat().st_mode & 0o077:
            raise AsrUnavailable('Toolkit credentials require private ownership and mode 0600')
        try:
            saved = json.loads(file.read_text())
            if not isinstance(saved, dict): raise ValueError()
        except (ValueError, OSError):
            raise AsrUnavailable('Toolkit credentials are unreadable; reopen private key entry') from None
        value = saved.get(name)
        if isinstance(value, str) and value.strip(): return value.strip()
    return os.environ.get(name) or None


def groq_key() -> str | None:
    return api_key('GROQ_API_KEY')


def _wav16(clip_path: str) -> str:
    wav = tempfile.mktemp(suffix=".wav")
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", clip_path, "-vn", "-ac", "1", "-ar", "16000", wav],
        capture_output=True,
    )
    if r.returncode != 0 or not os.path.exists(wav):
        raise AsrUnavailable(f"ffmpeg audio extract failed: {r.stderr.decode()[:200]}")
    return wav


def _groq(wav: str, key: str) -> dict | None:
    try:
        import httpx
        with open(wav, "rb") as f:
            resp = httpx.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                # Groq behind Cloudflare 403s non-browser UAs (error 1010)
                headers={"Authorization": f"Bearer {key}",
                         "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"},
                files={"file": ("audio.wav", f, "audio/wav")},
                data={"model": GROQ_MODEL, "response_format": "verbose_json",
                      "timestamp_granularities[]": "word"},
                timeout=120,
            )
        resp.raise_for_status()
        out = resp.json()
        words = out.get("words") or []
        if not words:
            for s in out.get("segments", []):
                words.extend(s.get("words", []))
        return {"text": out.get("text", ""), "words": words,
                "segments": out.get("segments", []), "engine": "groq"}
    except Exception as e:
        print(f"[asr] groq failed ({type(e).__name__}: {e}) — falling back to local mlx_whisper", flush=True)
        return None


def _deepgram(wav: str, key: str, keyterms: list[str] | None) -> dict:
    """Submit once. Deepgram timestamps already use seconds."""
    import httpx
    import math
    params = {"model": "nova-3", "punctuate": "true", "diarize": "true",
              "utterances": "true", "filler_words": "true"}
    if keyterms:
        params["keyterm"] = keyterms
    try:
        with open(wav, "rb") as stream:
            response = httpx.post("https://api.deepgram.com/v1/listen", params=params,
                headers={"Authorization": "Token " + key, "Content-Type": "audio/wav",
                         "Content-Length": str(os.fstat(stream.fileno()).st_size)},
                content=stream, timeout=httpx.Timeout(1800, connect=30))
        response.raise_for_status()
        data = response.json()
        results = data["results"]
        best = results["channels"][0]["alternatives"][0]
        words = []
        for item in best["words"]:
            start, end = float(item["start"]), float(item["end"])
            text = (item.get("punctuated_word") or item["word"]).strip()
            if not (text and 0 <= start <= end and math.isfinite(end)):
                raise ValueError("Invalid timing")
            words.append({"word": text, "start": start, "end": end,
                          "confidence": item.get("confidence"), "speaker": item.get("speaker")})
        if not words:
            raise ValueError("No speech")
        utterances = [{"text": u["transcript"], "start": u["start"], "end": u["end"],
                       "speaker": u.get("speaker"), "confidence": u.get("confidence")}
                      for u in results.get("utterances") or []]
        return {"text": best["transcript"], "words": words, "segments": utterances,
                "utterances": utterances, "engine": "deepgram", "model": "nova-3",
                "evidence_status": "FULL" if all(w["speaker"] is not None for w in words) else "PARTIAL",
                "provider_transcript_id": data.get("metadata", {}).get("request_id"),
                "provider_response": data}
    except (httpx.HTTPError, OSError, KeyError, IndexError, TypeError, ValueError, AttributeError):
        raise AsrUnavailable("Deepgram transcription failed or returned no usable speech. "
                             "Check the audio, key and credit. No alternate provider was used.") from None


def _mlx(wav: str) -> dict | None:
    try:
        import mlx_whisper
        out = mlx_whisper.transcribe(wav, path_or_hf_repo=MLX_MODEL, word_timestamps=True)
        words, segments = [], []
        for seg in out.get("segments", []):
            segments.append({"text": seg.get("text", ""),
                             "start": seg.get("start"), "end": seg.get("end")})
            for w in seg.get("words", []):
                words.append({"word": w.get("word", "").strip(),
                              "start": w.get("start"), "end": w.get("end")})
        return {"text": out.get("text", ""), "words": words,
                "segments": segments, "engine": "mlx"}
    except Exception as e:
        print(f"[asr] mlx_whisper failed ({type(e).__name__}: {e})", flush=True)
        return None


def _cache_path(clip_path: str, profile: str) -> Path:
    """Cache key = clip path + size + mtime, so a re-render invalidates it."""
    import hashlib
    st = os.stat(clip_path)
    h = hashlib.sha256(
        f"{os.path.abspath(clip_path)}|{st.st_size}|{int(st.st_mtime)}|{profile}".encode()
    ).hexdigest()[:16]
    d = Path(os.environ.get("ACQ_ASR_CACHE", "/tmp/acq_asr_cache"))
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{h}.json"


def transcribe(clip_path: str, use_cache: bool = True, *, profile: str = "audit",
               prompt: str | None = None, keyterms: list[str] | None = None, allow_fallback: bool = False) -> dict:
    """Transcribe with word timestamps. Raises AsrUnavailable when no engine works.

    CACHED by (path, size, mtime): the step-9 audit fan-out runs audit-audio,
    audit-captions and audit-script on the SAME delivered file, and each used to
    transcribe it independently — 3 identical ASR calls per clip. First caller pays,
    the rest hit the cache. A re-render changes mtime/size, so the cache self-invalidates.
    Set ACQ_ASR_CACHE to relocate; use_cache=False to force a fresh call.
    """
    if profile not in {"audit", "editorial_ingest"}:
        raise ValueError(f"unknown ASR profile: {profile}")
    cp = _cache_path(clip_path, f"deepgram-nova-3:{profile}:{keyterms!r}") if use_cache else None
    if cp and cp.exists():
        try:
            import json
            res = json.loads(cp.read_text())
            print(f"[asr] cache HIT ({res.get('engine')}, {len(res.get('words', []))} words)", flush=True)
            if res.get("engine") != "deepgram" or not res.get("words"):
                raise ValueError("Cache belongs to another provider")
            return res
        except Exception:
            pass                                     # corrupt cache -> re-transcribe
    key = api_key("DEEPGRAM_API_KEY")
    if not key:
        raise AsrUnavailable("Connect Deepgram using the private setup form.")
    wav = _wav16(clip_path)
    try:
        res = _deepgram(wav, key, keyterms)
        res["profile"] = profile
        if cp:
            try:
                import json
                cp.write_text(json.dumps(res))
            except Exception:
                pass                                 # cache write is best-effort
        return res
    finally:
        if os.path.exists(wav):
            os.unlink(wav)


if __name__ == "__main__":
    import json
    import sys
    r = transcribe(sys.argv[1])
    print(json.dumps({"engine": r["engine"], "n_words": len(r["words"]),
                      "text": r["text"][:200]}, indent=1))
