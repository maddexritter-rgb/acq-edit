> Current product policy: separate agent workers are removed. Retained agent-command fields are historical metadata, not an onboarding step. Use the existing chat.

# Installation and portable runtime verification

For the packaged new-Mac flow, start with [ONBOARDING.md](ONBOARDING.md). It installs a versioned user runtime and supplies the team reader; the source/developer recovery details below still apply.

Use a fresh checkout for a teammate installation or an upgrade. Keep existing projects and credentials in their configured external locations. The installer does not migrate project state. Onboarding registers skills in the toolkit project; personal discovery is an explicit optional install. See [skill discovery](SKILLS.md).

Reopen a saved review with `acq-edit open PROJECT_ID`, then `acq-edit serve`. Existing projects from other editors stay in their original installation.

Run `python3.11 scripts/install_engine.py filmcraft --check` for a read-only prerequisite check. The prebuilt FilmCraft runtime requires Apple silicon and macOS 15.7 or later. An explicit `--source-build` adds Git, Cargo, Rust 1.95+ and Xcode Command Line Tools.

The prebuilt archive is pinned in `release.json` by archive, manifest and executable SHA-256, source commit, architecture and minimum macOS. Extraction rejects traversal and links. Every installed file is verified on reuse; different or unreceipted files are preserved. Download/verification happens in a retained staging directory before promotion. The executable uses only macOS system libraries and keeps its original ad-hoc linker signature; Apple notarization is not claimed. Never disable Gatekeeper or managed policy to install it.

The packaging script `scripts/package_filmcraft_runtime.py` takes a clean pinned source checkout, its original build receipt, a locked `cargo tree -p filmcraft-cli --target aarch64-apple-darwin --edges normal --prefix none --format '{p}|{l}'` inventory and the matching Cargo registry source root. It checks the executable against the build receipt, checks architecture/system-library linkage and copies upstream notices, embedded-font notices, dependency license texts and corresponding MPL-covered sources. Missing registry license texts are retrieved at the crate's recorded upstream Git commit. The shipped manifest hashes every included file. Repackage only after reviewing the actual native build evidence.

The first prebuilt runtime was downloaded anonymously into an isolated installation on macOS 15.7.9 arm64. It exported and fully decoded a 25-frame H.264 test with 48 kHz audio; the saved timeline reopened identically except for transient clip selection. This is native runtime evidence, not clean-Mac, Gatekeeper, Intel, older-macOS or editorial acceptance.

After a successful explicitly requested pinned FilmCraft source build, the installer checks that tracked sources remain clean and that the executable can run `--help`. It creates a new immutable `.local/filmcraft-builds/<id>.json` receipt containing the source commit/origin, Cargo manifest/lockfile hashes, build command, Rust/Cargo versions, Apple tool paths, host architecture, selected build environment values, installer hash and executable size/hash. Repeat builds retain their earlier receipts. These are actual build inputs and outputs, not a claim of byte-identical reproducibility across hosts or native editing acceptance. System fonts and optional build inputs still require their own portable configuration.

## Repeating guided setup

`setup [filmcraft] [agent]` loads the existing configuration before prompting. Enter keeps each current value, including storage, Python, selected-engine paths and brain configuration. Fresh configurations default to this checkout's shared Python and selected integration paths. `~` expands to the current user's home, and paths containing spaces stay intact. Setup configures paths; it does not install software or open an editor.

Setup preserves advanced fields. It refuses to change an existing configuration from another editor.

Custom agent executables are stored per agent in `agentCommands`. Setup migrates an existing `agentCommand` into the prior default agent's entry, preserving its effective command when selecting a different default. Normal setup preserves these optional worker paths without asking about another CLI. Existing-chat editing does not use them. Legacy metadata records the command for each project's recorded agent; a Claude project cannot inherit a Codex command merely because Codex is now the default. The legacy field remains supported for its configured default agent. A one-time migration creates a backup even if all prompt answers are blank.

Malformed JSON, non-regular configuration files and configuration changes made while the prompts are open are refused without overwriting the original. Setup uses the service reservation for saving and checks existing job/native/intake journals read-only. A running review room/worker or work needing reconciliation must be settled first; setup never clears an operation or declares it safe to replay. Stop standalone intake/native commands before reconfiguration as well. Cancelled prompts, Ctrl-C and EOF do not save partial answers. Use `-` at the brain-directory prompt to leave that feature unconfigured; doctor will report the missing requirement.

## Health-check readiness

`node dist/cli.js doctor` prints one JSON report and exits 0 only when its required local checks pass. `readiness.blocking` identifies failures and repair steps; `readiness.optional` lists unavailable YouTube/Drive download tools without blocking local-footage editing. Missing or malformed toolkit configuration gives a setup repair and exit 1. Existing consumers can still inspect `skills`, `native`, credential-presence booleans and executable results; the new `dependencies` map provides stable check names.

Required checks include macOS, Node.js 24+, FFmpeg, ffprobe, toolkit Python, writable project storage, Deepgram key presence, verified packaged skills, local editorial brain configuration and the FilmCraft CLI. Use onboarding verification to check Deepgram authentication separately.

The brain probe reuses the packaged reader's configuration and token-file rules. It checks the configured HTTPS editorial-search endpoint and matching project, and that a token is locally available. It neither contacts the endpoint nor verifies the token's remote validity or scope. Key values and raw configuration/connector exceptions are excluded from the report. Repair instructions retain the separate restricted-reader setup; do not substitute an administrative database key. Agent login/account credit, API quotas, live brain retrieval, source-media processing and human/native acceptance are listed under `readiness.unverified`.

Doctor creates no SQLite database, config folder, project or credential file. It does not change permissions, materialize skills, launch an agent session, fetch guidance or modify editor timelines. Python probes disable bytecode writes. Storage access checks do not reserve space or prove future capacity; verified intake still checks actual transfers.

## Verified materialization

`materialize.py` validates every distribution path and SHA-256 before writing any runtime files. It rejects duplicate/traversing paths and symlink entries. It substitutes the checkout and configured asset paths only in the private runtime copy.

Active runtime files are written to a new staging directory before the runtime is exposed at `.local/skills`. Every skill entrypoint receives a short routing reference immediately after its YAML metadata, before canonical execution instructions. It links to the toolkit's shared [native execution routing](AGENT_WORKFLOW.md#native-execution-routing), including for directly invoked stage skills. The materializer preserves metadata and procedure bodies. Six distribution descriptions have explicit, reproducible portability corrections for valid discovery metadata; their canonical source hashes remain in the source manifest.

The runtime contains `.acq-materialization.json` with schema `acq-edit/materialization-v2`, recording the distribution-manifest hash, resolved asset/runtime locations, all resulting file hashes, routed entrypoints, the shared execution contract's hash and unresolved legacy references. `.local/portability.json` retains the unresolved-reference report. `doctor` reports this as `skills`; `python3 scripts/materialize.py --verify` performs the same read-only check without editor access. A verified runtime is not proof that optional dependencies are present or the native workflow is qualified.

A repeat with the same source package, execution contract and assets verifies the existing receipt and every runtime file without overwriting them. Missing, edited or extra source files, an unreceipted runtime, or changed package/asset paths cause a specific refusal. Python bytecode caches are excluded from the source comparison. Older development runtimes, including v1 receipts that routed only the master skill, remain untouched; use a fresh checkout to adopt this installer. Changing the shared execution contract invalidates verification until a fresh runtime is prepared.

Cooperating installer processes serialize through exclusive checkout-local reservations. If a process is killed, inspect the PID in `.local/materialize.lock` or `.local/engine-install.lock` and confirm the original process has terminated before manually reconciling that exact reservation. Failed staging directories are retained. Do not delete a reservation merely because installation appears slow. There is no automatic stale-lock takeover or in-place upgrade.

The FilmCraft installer refuses dirty checkouts, an unexpected origin or an existing checkout at a different commit before materialization/build. A failed clone or partially prepared Premiere installation is retained for inspection; a fresh checkout is the supported retry location. Existing Premiere panels and profiles are never replaced automatically. The shared Python environment installer is still a separate pip/venv step; the skill-runtime transaction does not make pip installation atomic or fully lock transitive Python dependencies.

## Historical qualification records

The following records describe previous installations. Use [current FilmCraft onboarding](ONBOARDING.md) for setup.

### Qualification recorded on 2026-10-23

A separate copy of the release-source files was installed under a path containing spaces, with an isolated `HOME`, on the development Mac. `npm ci --ignore-scripts`, TypeScript compilation, and the actual Python 3.11 shared-dependency installation succeeded. Resolve-only engine installation materialized all 681 skill files, and a second run preserved the exact receipt. No FilmCraft or Premiere runtime directories or global agent skill directories were created. Eleven files still report unresolved legacy references; those routes must not be treated as portable merely because materialization succeeded.

A second isolated checkout prepared and compiled the Premiere Agent Lab package and generated its local profile. It did not install the panel into Adobe or connect to the production host. The initial dependency audit reported seven advisories, including the newly updated [Zod resource-exhaustion advisory](https://github.com/advisories/GHSA-mrhx-c7xc-m3w5). The toolkit dependency lockfile was updated, Vitest/coverage were pinned to 4.1.12, and a fresh dependency install plus TypeScript compilation passed with zero npm audit findings. Original snapshot hashes and distribution override hashes are retained separately. This does not qualify a Premiere native workflow.

A subsequent fresh Premiere installation with isolated `HOME` exposed a missing runtime resource-copy step despite successful TypeScript compilation. The installer now validates and copies all 22 JSON resources, then initializes the actual packaged MCP transport and verifies required native tool registration. Fresh installation passed with 507 discovered tools. The generated ACQ Edit Agent CEP/UXP packages have distinct IDs, storage keys, mailbox and port; the production panel is not replaced. Three panel-isolation and four runtime-resource/startup failure-boundary regression tests pass. No panel was installed into Adobe and no host operation was executed by these installation checks.

On October 24, another fresh Premiere-only directory installation passed helper/compiler verification, npm installation, TypeScript compilation and actual MCP discovery. A synthetic 640×360/25 fps source with PCM tone audio exercised the original v2 selection → compiled → resolved → XML → independent exact-reproduction validator chain. It retained two 25-frame ranges and explicitly recorded no native host execution or editorial approval. Empty-HOME tests passed real helper/compiler imports; changed local compiler bytes and a one-frame change to the resolved selection were rejected while preserving previous XML. Missing-helper and changed-upstream snapshot tests also preserve the prior distribution. This is packaging and compiler evidence, not a Premiere render or clean-Mac qualification.

To reproduce that mechanical fixture after a fresh Premiere installation:

```sh
python3 scripts/premiere_assembly_fixture.py \
  --runtime "$PWD/.local/premiere-agent" \
  --output "$PWD/.local/premiere-agent/lab/runtime/fixtures/compiler-replay"
```

The output directory must be new. This fixture deliberately uses compiler replay mode with synthetic words and tone audio. It supplies no current-brain receipt, listening evidence or human approval and cannot satisfy the real-footage acceptance gate. It invokes no Premiere tool.

Nineteen installer regression tests cover corruption before writes, traversal/duplicates, local changes, incomplete/unreceipted runtimes, asset changes, symlinks, exclusive reservations, failed staging, engine-specific prerequisites and preserving a dirty FilmCraft checkout. The added cases cover direct-stage routing with preserved YAML/body, malformed or missing inputs, and read-only detection of changed runtime/contract bytes.

A fresh Resolve-only installation under another path with spaces verified all 681 runtime files, all 37 skill entrypoints, the contract hash and the actual CLI `doctor.skills` result. The skill validator passed all 37 metadata headers after the six portable-description corrections; their procedure bodies and canonical source hashes were unchanged. A repeat preserved every runtime file timestamp and its receipt, and no Premiere or FilmCraft runtime directories were installed. Four native-dispatch tests additionally verify rejection of wrong-engine, out-of-project and busy-project requests before adapter initialization, selected-only imports under the lock, and shared preparation without native adapter imports. These are routing and isolation checks, not a claim that a model cannot choose an incorrect tool or that all native workflows pass.

This is isolated-directory installation evidence on an existing Mac. It is **not** clean-Mac acceptance, an editor render test, a full shell-helper path-quoting audit, or an authenticated Codex/Claude workflow. The release gates in `ACCEPTANCE.md` remain open.

## Fresh FilmCraft source build

A fresh GitHub clone at toolkit commit `69c3e2c`, with the updated installer, installed shared Python dependencies and all 681 skill files. An isolated Rust 1.95.0 toolchain compiled the pinned FilmCraft source at `71438c627b5cbcfb550526c3971f4d0037733c5c` using the locked release build. No previous FilmCraft executable was copied, no Premiere integration was installed, and no Resolve integration was configured. macOS compiler/SDK preflight passed without `pkg-config`. The executable's SHA-256 was `e9d1255f873cd0feb72e8c184fecccc9f14f5a6ef8dada57da7dfcf1d93832ab`; the local receipt retained its actual source, toolchain and installer hashes. Doctor verified the executable and all 37 routed skills.

Four added installer tests cover macOS SDK requirements, missing SDK refusal, immutable build provenance and refusal after source drift. The full Python suite passes 173 tests. This is a fresh source/toolchain build on the development Mac; installed system tools and agent authentication were reused. Clean-Mac and both-agent installation acceptance remain open.

That newly built executable subsequently passed the real Codex build and browser caption-revision loop, including exact decoded audio, complete native caption-only comparison, immutable artifact hashes and late-feedback preservation. See `LIVE_AGENT_LOOP.md`. This adds native execution evidence without claiming clean-Mac or human acceptance.

## Portable procedure update

The later [portability update](PORTABILITY.md) replaces thirteen packaged workstation-specific paths or execution handoffs while retaining canonical hashes. A fresh runtime verifies 681 files and 37 entrypoints. The earlier eleven normalized-path warnings are resolved; improved shell-path detection now explicitly flags the optional live-stream launcher. This is a dependency warning, not a failed basic installation or proof that all optional workflows are qualified. Existing runtimes are preserved; install the update in a fresh checkout.

## Skill dependency verification

The later dependency update packages 38 owners and 683 files, including the required hook-copy cleanup skill. Installation verifies and pins the [explicit skill route inventory](SKILL_DEPENDENCIES.md) before exposing the runtime. Doctor reports scoped external routes separately from legacy path warnings. Unknown missing skills and stale inventory/policy records fail explicitly. Earlier 37-owner qualification results describe those historical snapshots; use a fresh checkout for the new package.

Agent dispatch and toolkit native commands now run this same read-only runtime verification before launching their agent/editor process. An unreceipted, changed or older runtime cannot silently run with a newer adapter. Failure retains the job/operation for reconciliation with no native child launched; it never overwrites the installed runtime. Use a fresh checkout with the matching distribution and rerun setup. This check does not install missing assets or establish native/editorial acceptance.

An actual hook-agent attempt exposed this gap: an older unreceipted development runtime rendered the base but lacked the helper's native hook geometry fields. The agent stopped without publishing, and the failed run was retained. The new preflight rejects that runtime. A fresh shared-dependency installation verified all 683 files and 38 entrypoints before another agent attempt; mock process tests separately cover invalid verifier output and refusal before native launch.

## Premiere lifecycle package

Fresh installations now register `lab_inspect_toolkit_workspace`, `lab_toolkit_project` and `lab_reconcile_toolkit_project` alongside the existing stage tools. The maintainer source manifest retains the original Lab server hash and its reviewed override; `premiere-distribution-additions.json` separately identifies the toolkit-owned lifecycle implementation. The distribution audit verifies its bytes, and future source snapshots refuse upstream name collisions rather than overwrite the addition. The compiled installation receipt also pins the resulting JavaScript. See [PREMIERE_STATE.md](PREMIERE_STATE.md) for scope, project preservation, current recovery limits and native qualification requirements.

The final lifecycle package was installed into another fresh directory on the development Mac. Verification passed for 683 skill files, five helper/bootstrap files, 184 compiled JavaScript/JSON files and 40 prepared panel files. Actual MCP discovery registered 509 tools, including both lifecycle endpoints. No panel was installed into Adobe and no native host operation was called by this check. Shared suites passed 261 Python and 79 service tests; the separately compiled lifecycle suite passed 17 simulated cases.

A subsequent fresh recovery-package installation verified the same 683 skill, five helper/bootstrap, 184 compiled and 40 panel files, and discovered 510 tools including `lab_reconcile_toolkit_project`. No Adobe installation or native host call occurred. The recovery checkpoint passes 267 Python, 88 service and 31 explicit lifecycle tests. The Python suite also corrected a test-only executable launcher so the suite itself works from a Python environment whose path contains spaces.

## Current package without opening headlines

Fresh installations exclude `text-hook`. Historical owner counts and hook fixtures above describe earlier snapshots. Existing materialized runtimes are preserved; use a fresh checkout for this package. Legacy projects with a headline contract require their pinned version for native editing.
