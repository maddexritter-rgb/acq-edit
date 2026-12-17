import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import onboard
from credentials import save_keys
from materialize import prepare

spec = importlib.util.spec_from_file_location('dg_asr', ROOT/'distribution/skills/_shared/asr.py')
asr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(asr)


class DeepgramTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        env = patch.dict(os.environ, {'ACQ_EDIT_CREDENTIALS_HOME':tmp.name,
                                     'ACQ_ASR_CACHE':tmp.name}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        save_keys(self.home, {'DEEPGRAM_API_KEY':'fixture-secret'})

    def test_only_deepgram_authenticated_without_media_or_key_output(self):
        with patch.object(onboard,'HOME',self.home), patch('urllib.request.urlopen') as get, contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertTrue(onboard.verify_connections())
        get.assert_called_once()
        request = get.call_args.args[0]
        self.assertEqual(request.full_url,'https://api.deepgram.com/v1/auth/token')
        self.assertEqual(request.get_header('Authorization'),'Token fixture-secret')
        self.assertIsNone(request.data)
        self.assertNotIn('fixture-secret',out.getvalue()+(self.home/'connection-check.json').read_text())

    def test_words_speakers_cache_and_invalid_responses(self):
        source = self.home/'source'
        source.write_bytes(b'source')
        wav = self.home/'window.wav'
        word = dict(word='hello',punctuated_word='Hello!',speaker=0,start=1.2,end=1.7,confidence=.97)
        best = dict(transcript='Hello!',words=[word])
        payload = dict(metadata={'request_id':'id'},results=dict(channels=[dict(alternatives=[best])],
                       utterances=[dict(transcript='Hello!',speaker=0,start=1.2,end=1.7)]))
        with patch.object(asr,'_wav16',return_value=str(wav)), patch('httpx.post') as post:
            post.return_value.json.return_value=payload
            wav.write_bytes(b'wave')
            result=asr.transcribe(str(source),profile='editorial_ingest')
            self.assertEqual(result['words'],[dict(word='Hello!',speaker=0,start=1.2,end=1.7,confidence=.97)])
            self.assertEqual(result['segments'][0]['speaker'],0)
            self.assertEqual(result['engine'],'deepgram')
            self.assertFalse(wav.exists())
            self.assertEqual(result,asr.transcribe(str(source),profile='editorial_ingest'))
            post.assert_called_once()
            self.assertEqual(post.call_args.args[0],'https://api.deepgram.com/v1/listen')
            self.assertEqual(post.call_args.kwargs['headers']['Authorization'],'Token fixture-secret')
            for words in ([],[dict(word,start=3)]):
                wav.write_bytes(b'wave')
                best['words']=words
                with self.assertRaises(asr.AsrUnavailable):
                    asr.transcribe(str(source),use_cache=False)
                self.assertFalse(wav.exists())

    def test_materialized_skills_exclude_external_setup(self):
        files,_=prepare(ROOT,self.home)
        self.assertFalse(any(name.startswith('monday/') for name in files))
        self.assertIn(b'DEEPGRAM_API_KEY',files['_shared/asr.py'])
        self.assertFalse(any(b'GEMINI_API_KEY' in value for value in files.values()))
