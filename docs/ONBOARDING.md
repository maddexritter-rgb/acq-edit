# Set up FilmCraft on a Mac

Work in the current Codex or Claude Code chat. Run the commands yourself. Explain one step at a time and resume from saved progress. Ask where to store projects if needed. Use FilmCraft automatically. Preserve prior installations, custom paths, credentials and projects. Never ask for secrets in chat.

## Prepare the checkout

For a source checkout, use public Git (or Download ZIP on the GitHub page):

```sh
brew install git
git clone https://github.com/maddexritter-rgb/acq-edit.git
cd acq-edit
brew bundle --file=Brewfile
export PATH="$(brew --prefix node@24)/bin:$(brew --prefix python@3.11)/bin:$PATH"
python3.11 scripts/onboard.py guide
```

Open that checkout in your agent. Direct setup is `python3.11 scripts/onboard.py filmcraft codex`
(substitute `claude` for `codex` in Claude Code). In a checkout, use `node dist/cli.js` instead of
`acq-edit` for service commands after setup, and `python3.11 scripts/onboard.py status` for progress.
Never bypass company restrictions; explain any blocked dependency to the user and their admin.

For an installed package use `acq-edit onboard status` and `acq-edit onboard filmcraft codex --non-interactive`. Check the package version first. Older packages may need an upgrade. For a checkout run the equivalent onboarding script above with `--non-interactive`. Append `--storage-root "/absolute/project/path"` for custom storage.

Use the current signed-in chat. Do not install or sign into another agent CLI. FilmCraft installs its pinned
headless runtime from a pinned prebuilt package on Apple-silicon Macs running macOS 15.7 or
later. Rust and Xcode build tools are not required for that runtime. Other architectures or
older macOS must be reported explicitly; never silently fall back to another editor or build.
A developer can explicitly choose `acq-edit onboard filmcraft codex --source-build`, which
requires Rust 1.95+ and Xcode Command Line Tools and can take longer than an edit.

Before engine onboarding, run `acq-edit media-check`. If neither FFmpeg tool nor an
FFmpeg formula is installed, run `acq-edit media-check --install-missing`. This uses
the existing Homebrew/Workbrew command. A present but broken/unlinked third-party
installation is preserved and reported for repair; do not uninstall it or trust a tap
automatically. If Homebrew requests tap trust, explain the exact tap and use its normal
user/admin decision. No `--ignore-dependencies` workaround or second Homebrew is needed.
The Brewfile and formula deliberately leave FFmpeg provisioning to this check.
The installer also executes both media binaries before expensive setup, on resume,
and the shared installer checks again after dependency changes.

## Register editing skills

Onboarding registers only five picker skills: edit, assembly-design, horizontal-to-vertical,
caption-clips and music. Other packaged owners stay internal. Claude Code uses
personal scope by default so skills appear in local chats outside the toolkit folder;
Codex uses workspace scope. Verify the five entries with skills check, then check the actual menu.
After installation, help the user reopen the project/session if its skill picker is stale.
For Codex, offer to make them available in all chats: run `acq-edit skills install --agent codex --scope user`
(or `claude`) when that scope is requested. For weekly updates add `--update-owned`; this
retargets only previously registered toolkit links, never replaces unrelated personal skills.
Registration also removes older receipt-owned internal picker entries, keeping their runtime
files intact. Refresh both workspace and personal scope if both were registered previously.

For standalone requests see [SKILLS.md](SKILLS.md).

## Connect editing services

Open the private local browser form during onboarding and stay available while the user fills it out. Reuse your saved key unless the user asks to replace them with `--reenter-keys`. The team bundle supplies the restricted editorial brain reader, fonts and assets.

The installer opens a local page with one password field for your Deepgram API key.
Paste and click **Save key**; blank keeps an existing key. The page expires after 15 minutes.

| Connection | Purpose | Where to get it |
| --- | --- | --- |
| Deepgram | Transcription, word timings and speaker labels | [Deepgram Console](https://console.deepgram.com/) |
| Editorial brain | Current shared editorial guidance | Included restricted team reader; no user signup |
| Codex or Claude Code | Editing reasoning and job execution | Use the existing signed-in chat |

```sh
acq-edit onboard verify
acq-edit doctor
```

`verify` checks read access without uploading media. It does not prove sufficient credit,
model-specific access or generation. `doctor` checks local paths, asset hashes, helper/runtime
integrity and the selected engine connection. A successful install is not yet a successful
clip. Credential files are kept outside the repo under `~/.config/acq-edit` with mode 0600.
Deepgram is the only API key required.


In a checkout run `python3.11 scripts/onboard.py verify` and `node dist/cli.js doctor`. Explain any failed check and retry it after repair. Never claim a render passed from a readiness check alone.

### Pasted Google Drive footage links

Homebrew/Workbrew installs rclone with ACQ Edit; no separate downloader application is needed.
When the user supplies a Drive link, route it to footage-fetch. The agent handles commands:

1. Run `drive-status`. It checks the downloader and lists connection names without tokens.
2. With no connection, say “I'll open Google sign-in. Choose the account that can open
   this footage.” Run `drive-login`; the browser handles Google login. Newly created
   connections request read-only metadata and download access. Never ask for a password
   or an OAuth token in chat, or for a second Claude/Codex login.
3. One existing Drive connection is selected automatically. If there are multiple, ask
   which work connection to use, then run `drive-connect NAME`; remember it for this installation. Do not guess between personal and work accounts or overwrite existing remotes.
4. Run `drive PROJECT_ID "PASTED_URL"`. The same command accepts a file or folder link;
   folders recursively import supported video/audio files. Originals stay on Drive,
   verified project copies go to `00_SOURCE`, and interrupted transfers retain their records.

The user only needs to paste the link and, on first use, sign into Google if needed.
Account readiness does not prove access to every link: explain sharing restrictions,
expired access or organization OAuth policy specifically. Do not bypass those controls.
If rclone is missing or old, use the machine's existing Homebrew/Workbrew installation
through the normal allowed command flow. Do not replace another installation or loop on
blocked commands. Drive login can wait until first Drive use; it does not block local files.
YouTube uses the installed yt-dlp. Private content still needs the user's access.


## First edit

Follow [the agent workflow](AGENT_WORKFLOW.md) to build a short clip from approved footage. Verify the FilmCraft export, open the local review room and show how to return timecoded feedback to the same chat. Stop there.
