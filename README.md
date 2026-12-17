# ACQ Edit

Edits use source-word storytelling, body captions, framing, music and requested graphics. Opening text headlines are not included.

A Mac-based editing toolkit for Codex and Claude Code. Give your agent footage and a brief. Review the resulting clips in a local browser, add timecoded feedback, and apply revisions without managing a timeline yourself.

**FilmCraft is the only editor.** Setup uses your existing Codex or Claude Code chat and asks for a Deepgram API key. Edits finish with a verified local export and a browser review room. No external delivery accounts are required.

This is a preview. See [the test history](docs/STATUS.md) for past evidence and remaining work.

## Individual skills

Use the whole `edit` workflow or just `assembly-design`, `horizontal-to-vertical`,
`caption-clips`, or `music`. Normal onboarding registers skills in the toolkit
workspace for Codex, and personally across local projects for Claude Code. You can also
install only selected skills.
[Skill picker setup and standalone workflows](docs/SKILLS.md) explain both options.

## Start here

Open this repo in Codex or Claude Code and say **“Help me get set up.”** Your agent will guide
you one step at a time, show you where to enter your Deepgram key privately and
help troubleshoot through your first clip. For a Homebrew/Workbrew package, ask your agent
to locate the installed toolkit and finish setup; it runs internal commands for you. The agent instructions are in
[AGENTS.md](AGENTS.md), with a [Claude Code entrypoint](CLAUDE.md) and one shared
[onboarding guide](docs/ONBOARDING.md).

Follow [guided onboarding](docs/ONBOARDING.md) from this checkout. Previously released packages may have different setup steps.

Rerunning `setup` keeps existing values when you press Enter. It offers the FilmCraft install path, preserves advanced settings and retains a private copy of the previous configuration when changes are saved. Agent choices are defaults for new projects; existing projects keep their identities. Stop the review service and finish or reconcile active work before changing setup.

`doctor` returns a JSON report with `readiness.ready`, blocking repair steps and optional intake dependencies. It exits 1 when a required prerequisite is missing, including before setup. It checks local brain configuration without retrieving guidance or printing keys. A ready result does not verify agent login/credit, API key validity or native editing quality.

Setup stores configuration and your Deepgram key under `~/.config/acq-edit`, outside the checkout. API key entry is hidden. Supply your own Deepgram API key. The team asset release supplies the restricted editorial-brain reader configuration automatically. No database service-role key belongs on a teammate's machine.

```sh
node dist/cli.js project "Workshop short clips"
node dist/cli.js source PROJECT_ID /absolute/path/recording.mp4
# Alternatives:
node dist/cli.js youtube PROJECT_ID https://www.youtube.com/watch?v=VIDEO_ID
node dist/cli.js drive PROJECT_ID https://drive.google.com/file/d/FILE_ID/view drive
node dist/cli.js drive-folder PROJECT_ID https://drive.google.com/drive/folders/FOLDER_ID drive
node dist/cli.js build PROJECT_ID "Design three complete, useful short clips."
node dist/cli.js serve
```

Open the authenticated loopback URL printed by `serve`. Editing stays in your current chat. `build` returns a job packet; follow `session-start` / `session-complete` in [the agent workflow](docs/AGENT_WORKFLOW.md). Apply revisions saves an exact request to copy back into your chat. No second agent CLI login or saved permission rules are required. Missing permissions or uncertain native outcomes stop the job with recoverable evidence. Do not treat an agent's completion message as a successful render.

Use `serve --no-worker` for feedback-only review. All editing stays in the existing chat. Separate agent workers are removed; the agent runs internal commands so users do not need terminal setup. `projects` lists persisted projects; `open PROJECT_ID` re-exports its state. The next `serve` session reopens the same projects, versions, and feedback.

## What stays constant

- FilmCraft projects keep their original identity. Other editors’ projects stay untouched.
- Assembly Design owns word selection and story construction; native adapters execute the design. [Compile exact source-word and paired-audio plans](docs/NATIVE_ASSEMBLY.md) before native construction.
- FilmCraft body captions use the [pinned caption-clips handoff](docs/NATIVE_CAPTIONS.md), with native text, two shadow layers, profile-selected motion and saved-project verification.
- `00_SOURCE` contains verified, project-owned copies. Work goes into `10_WORK`; published immutable renders go into `20_DELIVER`.
- Feedback is bound to an exact version. Applying revisions captures that version and its notes. Later notes stay separate. Changed clips return unreviewed.
- The [shared brain](docs/EDITORIAL_BRAIN.md) is read-only here. New design fetches current guidance with `brain PROJECT_ID REQUEST.json` and records its versions; approved edits do not change when guidance changes.
- [Source intake and recovery](docs/INTAKE.md) retains verified footage and tracks interrupted transfers.
- Remotion produces graphic assets. Final composition and export happen in FilmCraft.

## Development

```sh
npm test
npm run audit:distribution
python3 -m unittest discover -s tests -p '*_test.py'
```

[Architecture](docs/ARCHITECTURE.md) · [Agent workflow](docs/AGENT_WORKFLOW.md) · [FilmCraft setup](docs/ONBOARDING.md) · [Acceptance matrix](docs/ACCEPTANCE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)

`distribution/SOURCE_MANIFEST.json` records canonical source hashes, distribution hashes, and explicit portability transformations. `PORTABILITY_REPORT.json` records excluded assets and unresolved optional references. Canonical source and older repositories are never modified by this toolkit.

[The dependency inventory](docs/SKILL_DEPENDENCIES.md) covers 38 packaged owners and explicitly classified external routes. Installation and distribution audits reject unknown missing skill dependencies or stale inventory records.
