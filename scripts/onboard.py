#!/usr/bin/env python3
"""Resumable per-user setup. No editor mutation or external delivery during setup."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import urllib.error
from urllib.parse import quote
from asset_bundle import verify, digest

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get('ACQ_EDIT_HOME', str(Path.home()/'.config/acq-edit')))

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(dir=path.parent)
    with os.fdopen(fd, 'w') as stream:
        json.dump(data, stream, indent=2); stream.write('\n')
    os.replace(temporary, path)

def execute(args, **kwargs):
    print('Step: '+str(args[0])+' '+str(args[1] if len(args)>1 else ''), flush=True)
    subprocess.run([str(x) for x in args], check=True, cwd=ROOT, **kwargs)

def extract(archive, target):
    target = Path(target)
    if target.exists(): raise ValueError('Extraction destination already exists; preserved')
    with tarfile.open(archive, 'r:gz') as tf:
        for entry in tf.getmembers():
            name = Path(entry.name)
            if name.is_absolute() or '..' in name.parts or not (entry.isfile() or entry.isdir()):
                raise ValueError('Unsafe release archive member')
        target.mkdir(parents=True)
        tf.extractall(target, filter='data')

def download_assets(release, staging):
    """Public releases need no GitHub account. Preserve authenticated access if made private later."""
    spec=release['assets'];archive=staging/spec['archive']
    url=f"https://github.com/{release['repository']}/releases/download/{quote(spec['tag'],safe='')}/{quote(spec['archive'],safe='')}"
    request=urllib.request.Request(url,headers={'User-Agent':'ACQ-Edit-onboarding'})
    try:
        response=urllib.request.urlopen(request,timeout=60)
    except urllib.error.HTTPError as e:
        if e.code not in (401,403,404) or not shutil.which('gh'):
            raise ValueError('Release download unavailable. Check repository access and connection; no GitHub login is needed for public releases.') from e
        execute(['gh','release','download',spec['tag'],'--repo',release['repository'],'--pattern',spec['archive'],'--dir',staging])
    else:
        with response,archive.open('xb') as stream:
            shutil.copyfileobj(response,stream)
    return archive

def assets(release):
    spec = release['assets']
    parent = Path.home()/'Library/Application Support/ACQ Edit/assets'
    dest = parent/spec['version']
    if dest.is_symlink(): raise ValueError('Symlink asset destination refused')
    if dest.exists():
        verify(dest)
        if digest(dest/'asset-bundle.json') != spec['manifestSha256']:
            raise ValueError('Installed asset version differs; preserved')
        return dest
    parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=spec['version']+'.download-', dir=parent))
    archive = download_assets(release, staging)
    if digest(archive) != spec['sha256']: raise ValueError('Asset archive checksum mismatch')
    expanded = staging/'expanded'
    extract(archive, expanded)
    source = expanded/spec['version']; verify(source)
    if digest(source/'asset-bundle.json') != spec['manifestSha256']:
        raise ValueError('Asset manifest checksum mismatch')
    source.rename(dest)
    return dest

def install_fonts(bundle, target=None):
    manifest = json.loads((bundle/'asset-bundle.json').read_text())
    target = Path(target or Path.home()/'Library/Fonts/ACQEdit')
    if target.is_symlink(): raise ValueError('Font destination is a symlink; preserved')
    wanted = [(bundle/name, target/Path(name).name, sha) for name,sha in manifest['files'].items()
              if name.startswith('fonts/') and Path(name).suffix.lower() in {'.otf','.ttf'}]
    if not wanted: raise ValueError('Release has no fonts')
    # Validate the whole batch before writing; preserve different installed fonts.
    for source,dest,sha in wanted:
        if digest(source)!=sha or dest.is_symlink() or (dest.exists() and digest(dest)!=sha):
            raise ValueError('Font conflict or checksum mismatch: '+dest.name)
    target.mkdir(parents=True, exist_ok=True)
    for source,dest,sha in wanted:
        if not dest.exists():
            with dest.open('xb') as out, source.open('rb') as src: shutil.copyfileobj(src,out)
        if digest(dest)!=sha: raise ValueError('Font copy failed verification')
    return len(wanted)

def install_brain(bundle):
    source = bundle/'team/editorial-brain.json'
    value = json.loads(source.read_text())
    # This is the dedicated team gateway reader, never a personal/admin token.
    context = {'function_url':value['function_url'], 'project_ref':value['project_ref']}
    folder = HOME/'team-brain'; folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    token = folder/'read_token'; config = folder/'context.json'
    for path in (token,config):
        if path.is_symlink(): raise ValueError('Brain configuration symlink refused')
    if token.exists() or config.exists():
        if not token.is_file() or not config.is_file(): raise ValueError('Incomplete existing brain config; preserved')
        if json.loads(config.read_text())!=context or token.read_text().strip()!=value['token']:
            raise ValueError('Existing brain config differs; explicit credential rotation required')
        if token.stat().st_mode & 0o077: raise ValueError('Brain token needs mode 0600')
    else:
        save(config,context)
        with os.fdopen(os.open(token,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as out: out.write(value['token']+'\n')
    return folder

def verify_connections():
    credential_home=Path(os.environ.get('ACQ_EDIT_CREDENTIALS_HOME',str(HOME)))
    saved = json.loads((credential_home/'credentials.json').read_text()) if (credential_home/'credentials.json').exists() else {}
    endpoints = {'DEEPGRAM_API_KEY':('https://api.deepgram.com/v1/auth/token','Authorization')}
    results=[]
    for name,(url,header) in endpoints.items():
        token = saved.get(name) or os.environ.get(name)
        if not token: results.append({'service':name,'status':'missing'}); continue
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={header:'Token '+token.strip()}),timeout=30) as response:
                response.read(1024)  # Never display account/transcript data.
            results.append({'service':name,'status':'read-verified'})
        except urllib.error.HTTPError as e: results.append({'service':name,'status':'billing-required' if e.code==402 else 'failed','http':e.code})
        except (OSError,urllib.error.URLError): results.append({'service':name,'status':'unreachable'})
    save(HOME/'connection-check.json',{'results':results,'qualification':'Read access only; not billing balance, model generation or an editing test'})
    print(json.dumps(results,indent=2))
    return all(x['status']=='read-verified' for x in results)

def ensure_credentials(reenter=False):
    """Reuse private shared keys; presence is not provider authentication."""
    from credentials import KEYS
    root = Path(os.environ.get('ACQ_EDIT_CREDENTIALS_HOME', str(HOME)))
    file = root/'credentials.json'
    saved = {}
    if file.exists() or file.is_symlink():
        if file.is_symlink() or file.stat().st_uid != os.getuid() or file.stat().st_mode & 0o077:
            raise ValueError('Credential file needs private ownership/mode 0600; existing file preserved')
        try:
            saved = json.loads(file.read_text())
            if not isinstance(saved, dict): raise ValueError()
        except (ValueError, OSError):
            raise ValueError('Existing credentials are unreadable; use private key setup to repair') from None
    complete = all(isinstance(os.environ.get(key) or saved.get(key), str) and
                   (os.environ.get(key) or saved.get(key)).strip() for key in KEYS)
    if complete and not reenter:
        print('Reusing your saved Deepgram key. Run onboard verify for a provider read check.')
        return 'reused'
    execute(['node', 'dist/cli.js', 'credentials'])
    return 'entered'


def register_picker_skills(agent, bundle):
    from agent_skills import default_scope
    scope = default_scope(agent)
    execute(['python3.11', 'scripts/agent_skills.py', 'install', '--agent', agent,
             '--scope', scope, '--update-owned', '--assets', bundle])
    execute(['python3.11', 'scripts/agent_skills.py', 'check', '--agent', agent, '--scope', scope])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', nargs='?', default='guide', choices=['guide','filmcraft','status','verify'])
    parser.add_argument('agent',nargs='?',choices=['codex','claude'],default='codex')
    parser.add_argument('--non-interactive', action='store_true', help='Use saved/default settings and explicit --storage-root; key entry remains in the browser')
    parser.add_argument('--storage-root', type=Path)
    parser.add_argument('--reenter-keys', action='store_true', help='Open private entry even when a Deepgram key exists')
    parser.add_argument('--source-build',action='store_true',help='Explicit FilmCraft source build; requires Rust and build tools')
    a=parser.parse_args()
    if a.action=='guide':
        print('Your personal setup guide runs in Codex or Claude Code.')
        print('Open this installed folder in your agent:')
        print(ROOT)
        print('Then say: Help me get set up. Read AGENTS.md and docs/ONBOARDING.md, '
              'walk me through one step at a time, and resume any existing progress.')
        print('Your agent will explain the account links and help with questions. '
              'Your agent opens a local setup page: paste your Deepgram API key and click Save key.')
        return
    if a.action=='status':
        state=ROOT/'.local/onboarding.json'
        print(state.read_text() if state.exists() else '{"status":"not-started"}')
        return
    from runtime_environment import execution_environment
    os.environ.update(execution_environment())
    if a.action=='verify': sys.exit(0 if verify_connections() else 1)
    if sys.platform!='darwin': raise ValueError('This release requires macOS')
    for command in ['node','npm','python3.11','ffmpeg','ffprobe','fc-scan']:
        if not shutil.which(command): raise ValueError('Missing '+command+'; see docs/ONBOARDING.md')
    ROOT.joinpath('.local').mkdir(exist_ok=True)
    lock=ROOT/'.local/onboarding.lock'
    fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f: json.dump({'pid':os.getpid()},f)
    try:
        state_file=ROOT/'.local/onboarding.json'
        state=json.loads(state_file.read_text()) if state_file.exists() else {'backend':a.action,'agent':a.agent,'steps':{}}
        if state['backend']!=a.action: raise ValueError('This runtime is already configured for another backend; preserve it and use a separate installation')
        state['agent']=a.agent
        if os.environ.get('ACQ_EDIT_PREVIOUS_RUNTIME') and os.environ['ACQ_EDIT_PREVIOUS_RUNTIME']!=str(ROOT):state['previousRuntime']=os.environ['ACQ_EDIT_PREVIOUS_RUNTIME']
        def stage(name,work):
            state['currentStep']=name; state['status']='running';save(state_file,state)
            started=time.monotonic()
            try:
                result=work();state['steps'][name]='completed'
            except Exception:
                state['steps'][name]='failed';state['status']='failed';raise
            finally:
                state.setdefault('timings',{}).setdefault(name,[]).append(round(time.monotonic()-started,3));save(state_file,state)
            return result
        def prerequisites():
            from install_engine import preflight
            result=preflight(a.action,a.source_build)
            if result['errors']:raise ValueError('Selected engine prerequisites: '+ '; '.join(result['errors']))
        stage('prerequisites',prerequisites)
        release=json.loads((ROOT/'release.json').read_text())
        bundle=stage('assets',lambda:assets(release))
        stage('fonts',lambda:install_fonts(bundle))
        brain=stage('brain',lambda:install_brain(bundle))
        stage('skill-discovery',lambda:register_picker_skills(a.agent,bundle))
        if not (ROOT/'dist/cli.js').exists():
            stage('service',lambda:(execute(['npm','ci','--ignore-scripts']),execute(['npm','run','build'])))
        if not (ROOT/'.local/venv/bin/python').exists() or state['steps'].get('shared')!='completed':
            stage('shared',lambda:execute(['bash','scripts/install_shared.sh']))
        else: stage('shared-check',lambda:execute([ROOT/'.local/venv/bin/python','python/check_framing_dependencies.py']))
        if state['steps'].get('engine')!='completed':
            stage('engine',lambda:execute(['python3.11','scripts/install_engine.py',a.action,'--assets',bundle]+(['--source-build'] if a.source_build else [])))
        else: stage('skills-check',lambda:execute(['python3.11','scripts/materialize.py','--verify']))
        env={**os.environ,'ACQ_EDIT_TEAM_BRAIN_DIR':str(brain)}
        stage('configuration',lambda:execute(['node','dist/cli.js','setup',a.action,a.agent]+(['--non-interactive'] if a.non_interactive else [])+(['--storage-root',str(a.storage_root)] if a.storage_root else []),env=env))
        stage('credentials',lambda:ensure_credentials(a.reenter_keys))
        stage('doctor',lambda:execute(['node','dist/cli.js','doctor']))
        state.update(status='editing-configured',currentStep='doctor')
        save(state_file,state)
        print('FilmCraft configured. Run acq-edit onboard verify before an editing test.')
    finally: lock.unlink()

if __name__=='__main__':
    try: main()
    except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as e:
        print('Onboarding stopped: '+str(e),file=sys.stderr);sys.exit(1)
