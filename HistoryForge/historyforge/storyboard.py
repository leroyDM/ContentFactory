"""Bounded local-LLM storyboards: data selects real, procedural 2D actions."""
from copy import deepcopy
import json
from .research import ValidationError, compile_script, text

ACTION_DESCRIPTIONS = {
    'walk_landscape': 'A traveller walks with articulated arms and legs across a plateau; clouds and river move.',
    'plateau_reveal': 'A traveller points while the plateau cross-section rises to explain elevated land.',
    'five_courts': 'Five stylised palace gates rise in sequence; flags wave and courtiers walk.',
    'court_life': 'Courtiers walk and exchange a manuscript in a stylised palace courtyard.',
    'travel_exchange': 'Travellers walk carrying manuscripts and textiles toward a courtyard.',
    'exchange_goods': 'Two figures extend their arms to pass a manuscript between them.',
    'workshop': 'A painter moves a brush and leaves visible paint; a smith strikes metal; a carver chips stone.',
    'paint_art': 'A painter moves a brush across a canvas and leaves coloured strokes.',
    'build_arch': 'A mason lifts stones as a stylised architectural arch assembles block by block.',
}


def validate_storyboard(plan, script):
    if not isinstance(plan,dict) or set(plan) != {'version','research_digest','attribution','scenes'}:
        raise ValidationError('Invalid storyboard fields.')
    if type(plan['version']) is not int or plan['version'] != 1:
        raise ValidationError('Storyboard version must be 1.')
    if plan['research_digest'] != script['research_digest']:
        raise ValidationError('Storyboard does not match reviewed research.')
    text(plan['attribution'],'Storyboard attribution',1000)
    scenes = plan['scenes']
    if not isinstance(scenes,list) or len(scenes) != len(script['scenes']):
        raise ValidationError('Storyboard must cover every scene.')
    for entry,scene in zip(scenes,script['scenes'],strict=True):
        if not isinstance(entry,dict) or set(entry) != {'id','actions'} or entry['id'] != scene['id']:
            raise ValidationError('Storyboard scene IDs must match in order.')
        actions = entry['actions']
        if not isinstance(actions,list) or len(actions) != len(scene.get('beats',[scene])):
            raise ValidationError('Storyboard must provide exactly one action per narration beat.')
        if any(not isinstance(a,str) or a not in ACTION_DESCRIPTIONS for a in actions):
            raise ValidationError('Unknown storyboard action.')
    return deepcopy(plan)


def plan_storyboard(pack, *, model='qwen3:8b', provider=None):
    """One bounded request per beat; returned strings are never executed."""
    from ai_software_company.providers.base import ChatMessage, ChatRequest
    from ai_software_company.providers.ollama import OllamaProvider
    from ai_software_company.providers.settings import OllamaConfig
    script = compile_script(pack)
    provider = provider or OllamaProvider(OllamaConfig(model=model,num_predict=128,temperature=0.7,keep_alive_seconds=300))
    records, scenes = [], []
    for scene in script['scenes']:
        beats = scene.get('beats',[scene])
        actions=[]
        for index,beat in enumerate(beats):
            schema={'type':'object','additionalProperties':False,'required':['action'],
                    'properties':{'action':{'type':'string','enum':list(ACTION_DESCRIPTIONS)}}}
            prompt=('Choose the one animation action that most directly illustrates the NARRATION below. '
                    'Use the scene context to resolve vague wording. Reply with the JSON action field only.\n'
                    +'AVAILABLE ACTIONS: '+json.dumps(ACTION_DESCRIPTIONS)+'\n'
                    +'SCENE CONTEXT: '+scene['title']+'\n'
                    +'NARRATION: '+beat['en'])
            response=provider.chat(ChatRequest((ChatMessage('user',prompt),),think=False,
                                    json_schema=json.dumps(schema),max_output_tokens=128))
            if response.truncated:
                raise ValidationError('Local model truncated its storyboard; no partial plan was accepted.')
            try:
                def unique_object(items):
                    result={}
                    for key,value in items:
                        if key in result: raise ValueError('Duplicate JSON key.')
                        result[key]=value
                    return result
                result=json.loads(response.content,object_pairs_hook=unique_object)
            except (ValueError,TypeError):
                raise ValidationError('Local model did not return a valid storyboard object.') from None
            if not isinstance(result,dict) or set(result)!={'action'}:
                raise ValidationError('Local model returned unexpected storyboard fields.')
            if not isinstance(result['action'],str) or result['action'] not in ACTION_DESCRIPTIONS:
                raise ValidationError('Unknown storyboard action.')
            actions.append(result['action'])
            records.append({'scene':scene['id'],'beat':index+1,'model':response.model,'provider':response.provider,
                            'prompt':prompt,'response':response.content,'finish_reason':response.finish_reason,
                            'input_tokens':response.input_tokens,'output_tokens':response.output_tokens})
        scenes.append({'id':scene['id'],'actions':actions})
    plan = validate_storyboard({'version':1,'research_digest':script['research_digest'],
        'attribution':'Original procedural HistoryForge 2D artwork and articulated animation. Illustrative scenes, not exact historical reconstructions.',
        'scenes':scenes},script)
    return plan, {'model':model,'endpoint':'loopback Ollama','think':False,'requests':records,
                  'scope':'Model selects supported actions; local Python renders characters and objects. No image or video service.'}
