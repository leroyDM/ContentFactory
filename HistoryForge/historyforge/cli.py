"""Operator commands for reviewed research and local documentary production."""
import argparse
import json
from pathlib import Path
import sys
import subprocess
from ai_software_company.errors import CompanyError
from .research import ValidationError, approve, compile_script, validate
from .storage import load, save


def main(argv=None):
    parser = argparse.ArgumentParser(prog='historyforge',description=__doc__)
    sub = parser.add_subparsers(dest='command',required=True)
    for name in ('validate','review','script','produce','storyboard'):
        item = sub.add_parser(name)
        item.add_argument('--pack',type=Path,required=True)
        if name=='validate':
            item.add_argument('--draft',action='store_true')
        if name in ('review','script','storyboard'):
            item.add_argument('--output',type=Path,required=True)
        if name=='storyboard':
            item.add_argument('--model',default='qwen3:8b',help='Installed local Ollama model; never downloads models.')
        if name=='review':
            item.add_argument('--reviewer',required=True)
            item.add_argument('--notes',required=True,help='Record what sources and translations you checked.')
        if name=='produce':
            item.add_argument('--root',type=Path,required=True)
            item.add_argument('--name',required=True)
            item.add_argument('--speed',type=float,default=1.0,help='Aman uses 1.0 to preserve the approved natural pace.')
            item.add_argument('--voice',choices=('Aman','hm_omega','hm_psi'),default='Aman',help='Aman is the default. Retired Kokoro names only support existing-run compatibility.')
            item.add_argument('--pause-style',choices=('standard','compact'),default='standard',help='Compact shortens added pauses without changing speech speed; standard retains earlier spacing.')
            item.add_argument('--visuals',type=Path,help='Reviewed-pack-bound reference illustration manifest, relative to root.')
            item.add_argument('--visual-style',choices=('illustrated','motion-comic'),default='illustrated',help='Illustrated diagrams or a richer graphic-novel panel treatment; requires --visuals for motion-comic.')
            item.add_argument('--storyboard',type=Path,help='Local 2D action plan, bound to the reviewed pack; no reference images needed.')
            item.add_argument('--resume',action='store_true')
            item.add_argument('--refresh-video',action='store_true',help='Rebuild owned video and graphics, retaining verified speech; requires --resume.')
    doctor = sub.add_parser('doctor')
    doctor.add_argument('--root',type=Path,required=True)
    for name in ('qa','status'):
        item = sub.add_parser(name)
        item.add_argument('--output',type=Path,required=True)
        if name=='qa':
            item.add_argument('--root',type=Path,required=True)
    args = parser.parse_args(argv)
    try:
        if args.command=='doctor':
            from .production import doctor
            result = doctor(args.root)
        elif args.command=='qa':
            from .production import qa
            result = qa(args.root,args.output)
        elif args.command=='status':
            result = load(args.output/'production.json')
        else:
            pack = load(args.pack)
            if args.command=='validate':
                validate(pack,require_review=not args.draft)
                result = {'status':'valid','review_required':args.draft,'claims':len(pack['claims'])}
            elif args.command=='storyboard':
                from .storyboard import plan_storyboard
                evidence = args.output.with_suffix('.model.json')
                if args.output.exists() or evidence.exists():
                    raise ValidationError('Storyboard or model evidence exists; use a new filename.')
                plan,record = plan_storyboard(pack,model=args.model)
                save(evidence,record)
                save(args.output,plan)
                result = {'status':'saved','output':str(args.output),'evidence':str(evidence)}
            elif args.command in ('review','script'):
                if args.output.exists():
                    raise ValidationError('Output exists; use a new filename to preserve prior review history.')
                result = approve(pack,args.reviewer,args.notes) if args.command=='review' else compile_script(pack)
                save(args.output,result)
                result = {'status':'saved','output':str(args.output)}
            else:
                from .production import produce
                result = produce(args.root,pack,args.name,resume=args.resume,refresh_video=args.refresh_video,speed=args.speed,visuals=args.visuals,voice=args.voice,storyboard=args.storyboard,visual_style=args.visual_style,pause_style=args.pause_style)
        print(json.dumps(result,ensure_ascii=True,indent=2))
        return 1 if result.get('status')=='failed' else 0
    except (ValueError,OSError,RuntimeError,CompanyError,subprocess.SubprocessError) as error:
        print(json.dumps({'status':'failed','error':str(error)},ensure_ascii=True),file=sys.stderr)
        return 1


if __name__=='__main__':
    raise SystemExit(main())
