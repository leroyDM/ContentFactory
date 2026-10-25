"""Retain tests, build, clean-install, preservation and real production evidence."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

ROOT=Path(__file__).resolve().parents[1]


def main():
    report={'started_at':datetime.now(timezone.utc).isoformat(),'steps':[],'status':'running'}
    def source_hashes():
        return {path.relative_to(ROOT).as_posix():hashlib.sha256(path.read_bytes()).hexdigest()
                for directory in ('historyforge','src','tests','scripts') for path in (ROOT/directory).rglob('*.py')}
    report['source_hashes']=source_hashes()
    evidence=ROOT/'instructions/evidence/validation.json'
    def save():
        evidence.write_text(json.dumps(report,indent=2),encoding='utf-8')
    environment=os.environ.copy()
    environment.update(UV_CACHE_DIR=str(ROOT/'.tools/uv-cache'),PYTHONDONTWRITEBYTECODE='1')
    def run(name,argv,timeout=180):
        print('Running '+name+'...',flush=True)
        result=subprocess.run([str(x) for x in argv],cwd=ROOT,env=environment,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
        report['steps'].append({'name':name,'command':[str(x) for x in argv],'exit_code':result.returncode,
                                'stdout':result.stdout,'stderr':result.stderr})
        save()
        if result.returncode:
            raise RuntimeError(name+' failed; inspect validation.json')
        return result.stdout
    try:
        run('unit-and-regression',[sys.executable,'-m','pytest','-q','--tb=short','-p','no:cacheprovider'])
        environment['HISTORYFORGE_MEDIA_TEST']='1'
        run('actual-ffmpeg-integration',[sys.executable,'-m','pytest','tests/test_production.py','-m','media','-q','--tb=short','-p','no:cacheprovider'])
        run('original-series-preserved',['git','-c','safe.directory='+ROOT.as_posix(),'diff','--exit-code','af5bf94','--','Series'])
        run('source-and-wheel-build',[sys.executable,'-m','build','--installer','uv'])
        wheel=ROOT/'dist/historyforge-0.1.0-py3-none-any.whl'
        company=ROOT.parent/'AI-Software-Company/dist/ai_software_company-0.1.0-py3-none-any.whl'
        report['installed_framework_wheel_sha256']=hashlib.sha256(company.read_bytes()).hexdigest()
        fresh=ROOT/'.tools'/('installed-'+uuid.uuid4().hex[:10])
        run('fresh-environment',[sys.executable,'-m','venv','--without-pip',fresh])
        python=fresh/'Scripts/python.exe'
        run('offline-clean-wheel-install',[shutil.which('uv'),'pip','install','--python',python,'--offline','--no-deps',company,wheel])
        smoke="from pathlib import Path; import sys,historyforge; from importlib.resources import files; from src.llm_client import LLMClient; assert Path(historyforge.__file__).is_relative_to(Path(sys.prefix)); assert 'Geography research' in files('Prompts.Research').joinpath('geography.md').read_text(); print('Installed package and prompts verified')"
        run('isolated-import-and-resources',[python,'-I','-c',smoke])
        run('installed-reviewed-pack-validation',[python,'-I','-m','historyforge','validate','--pack',ROOT/'examples/deccan-reviewed.json'])
        run('installed-script-command',[python,'-I','-m','historyforge','script','--pack',ROOT/'examples/deccan-reviewed.json','--output',fresh/'script.json'])
        report['production_qa']=json.loads(run('actual-hindi-film-qa',[sys.executable,'-m','historyforge','qa','--root',ROOT,'--output',ROOT/'Output/run_deccan_v1']))
        report['wheel_sha256']=hashlib.sha256(wheel.read_bytes()).hexdigest()
        if source_hashes()!=report['source_hashes']:
            raise RuntimeError('Source changed during verification; rerun against a stable tree.')
        report['status']='passed'
        return 0
    except Exception as error:
        report.update(status='failed',error=str(error))
        print(str(error),file=sys.stderr)
        return 1
    finally:
        report['finished_at']=datetime.now(timezone.utc).isoformat()
        save()


if __name__=='__main__':
    raise SystemExit(main())
