"""Exercise installed lifecycle code with a deterministic provider and real commands."""
from pathlib import Path
import json
import os
import shutil
import sys
from tempfile import TemporaryDirectory
from ai_software_company.providers import ChatResponse
from ai_software_company.runtime.agents import Agents
from ai_software_company.runtime.orchestrator import Orchestrator
from ai_software_company.runtime.projects import Projects
from ai_software_company.workspace import Workspace


class FixtureProvider:
    def __init__(self):
        self.engineering_calls=0

    def chat(self,request):
        role=request.messages[0].content
        if 'Implement exactly' in role:
            self.engineering_calls+=1
            result={'summary':'Implement checked answer','files':[{'path':'answer.py','content':f'answer = {0 if self.engineering_calls==1 else 4}\n'}]}
        elif 'Plan acceptance' in role:
            result={'commands':['check'],'checks':['Actual answer is four']}
        else:
            result={'verdict':'PASS','findings':[]}
        return ChatResponse('fixture','fixture',json.dumps(result))


def main():
    source=Path(sys.argv[1]).resolve()
    with TemporaryDirectory(dir=source/'.tools',prefix='runtime-install-') as directory:
        parent=Path(directory)
        company,managed=parent/'company',parent/'managed'
        company.mkdir()
        managed.mkdir()
        for name in ('.ai-company.json','pyproject.toml','company.toml'):
            shutil.copyfile(source/name,company/name)
        os.chdir(company)
        projects=Projects(Workspace(company,parent))
        projects.register('installed','Installed test',managed,'Implement a tested answer')
        assert projects.inspect('installed')['files']==[]
        projects.set_plan('installed',{'version':1,'project_id':'installed',
            'commands':{'check':{'argv':[sys.executable,'-c','import answer; assert answer.answer == 4'],'timeout_seconds':10}},
            'milestones':[{'id':'M1','title':'Answer','objective':'Tested answer','acceptance_criteria':['Answer equals four']}],
            'tasks':[{'id':'T1','milestone_id':'M1','objective':'Implement answer','files':['answer.py'],
                'acceptance_criteria':['Answer is four'],'definition_of_done':['Actual command passes'],
                'dependencies':[],'commands':['check']}]})
        projects.approve('installed','Acceptance fixture')
        provider=FixtureProvider()
        runner=Orchestrator(projects,Agents(provider))
        runner.control('installed',pause=True)
        assert runner.run('installed')['status']=='PAUSED'
        runner.control('installed',pause=False)
        result=runner.run('installed')
        assert result['status']=='COMPLETE' and provider.engineering_calls==2
        assert not projects.load_json('installed','attempts/T1/1/command-check.json')['ok']
        assert projects.load_json('installed','attempts/T1/2/command-check.json')['ok']
        assert Orchestrator(Projects(Workspace(company,parent)),Agents(provider)).run('installed')['status']=='COMPLETE'
        print(json.dumps({'status':'passed','provider':'deterministic fixture','real_command_fix_loop':True,'pause_resume_restart':True}))
        os.chdir(source)


if __name__=='__main__':
    main()
