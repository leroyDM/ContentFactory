"""Reviewed bilingual claim packs; evidence presence is not evidence truth."""
from copy import deepcopy
from datetime import date, datetime, timezone
import hashlib
import json
import re
from urllib.parse import urlsplit


class ValidationError(ValueError):
    pass


def text(value, label, maximum=600):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or any(ord(c) < 32 for c in value):
        raise ValidationError(f'{label} must be nonempty, bounded text without control characters.')
    return value


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}', value):
        raise ValidationError('Invalid source or claim ID.')
    return value


def digest(pack):
    content = {key: value for key, value in pack.items() if key != 'review'}
    return hashlib.sha256(json.dumps(content, sort_keys=True, ensure_ascii=False, allow_nan=False).encode('utf-8')).hexdigest()


def validate(pack, *, require_review=True):
    if not isinstance(pack, dict) or set(pack) - {'version','title','series','language','subtitle_language','sources','claims','review','pronunciations','phonemes'}:
        raise ValidationError('Unknown research pack fields.')
    if type(pack.get('version')) is not int or pack['version'] != 1:
        raise ValidationError('Research pack version must be 1.')
    text(pack.get('title'), 'Title', 100)
    text(pack.get('series'), 'Series', 100)
    if pack.get('language') not in {'hi','hi-en'} or pack.get('subtitle_language') != 'en':
        raise ValidationError('Use Hindi or Hinglish narration and English subtitles.')
    pronunciations = pack.get('pronunciations')
    if pronunciations is not None:
        if not isinstance(pronunciations,dict) or not 1 <= len(pronunciations) <= 40:
            raise ValidationError('Provide one to forty pronunciation spellings.')
        if any(not isinstance(key,str) for key in pronunciations):
            raise ValidationError('Pronunciation keys must be text.')
        if len({key.lower() for key in pronunciations}) != len(pronunciations):
            raise ValidationError('Duplicate pronunciation spelling.')
        for key,value in pronunciations.items():
            if not re.fullmatch(r'[A-Za-z]+(?:[ -][A-Za-z]+)*',key) or len(key)>80:
                raise ValidationError('Pronunciation keys must be English words or phrases.')
            if not isinstance(value,str) or not re.fullmatch('[\u0900-\u097f ]{1,80}',value) or not value.strip():
                raise ValidationError('Pronunciations must be bounded Devanagari spellings.')
    phonemes = pack.get('phonemes')
    if phonemes is not None:
        from .narration import validate_phonemes
        if not isinstance(phonemes,dict) or not phonemes or not pronunciations or not set(phonemes) <= set(pronunciations):
            raise ValidationError('Phoneme overrides require matching reviewed pronunciation keys.')
        if len({pronunciations[key] for key in phonemes}) != len(phonemes):
            raise ValidationError('Phoneme overrides need distinct pronunciation spellings.')
        for value in phonemes.values():
            validate_phonemes(value)
    sources = pack.get('sources')
    if not isinstance(sources, list) or not 1 <= len(sources) <= 30:
        raise ValidationError('Provide between 1 and 30 sources.')
    source_ids = set()
    for source in sources:
        if not isinstance(source, dict) or set(source) != {'id','title','url','accessed','locator','notes'}:
            raise ValidationError('Each source needs ID, title, URL, access date, locator and review notes.')
        sid = identifier(source['id'])
        if sid in source_ids:
            raise ValidationError('Duplicate source ID.')
        source_ids.add(sid)
        for key in ('title','url','locator','notes'):
            text(source[key], key, 1000)
        url = urlsplit(source['url'])
        if url.scheme != 'https' or not url.hostname or url.username or url.password:
            raise ValidationError('Source URLs must be public HTTPS references without credentials.')
        try:
            if date.fromisoformat(source['accessed']) > date.today():
                raise ValueError
        except (ValueError, TypeError):
            raise ValidationError('Invalid source access date.') from None
    claims = pack.get('claims')
    if not isinstance(claims, list) or not 1 <= len(claims) <= 40:
        raise ValidationError('Provide between 1 and 40 scene claims.')
    claim_ids = set()
    for claim in claims:
        required = {'id','title','classification','source_ids','hi','en','visual_prompt'}
        if not isinstance(claim, dict) or not required <= set(claim) or set(claim) - required - {'beats'}:
            raise ValidationError('Each claim needs bilingual text, classification, references and a visual prompt.')
        cid = identifier(claim['id'])
        if cid in claim_ids:
            raise ValidationError('Duplicate claim ID.')
        claim_ids.add(cid)
        for key, limit in [('title',64),('hi',600),('en',600),('visual_prompt',600)]:
            text(claim[key], key, limit)
        if not re.search('[\u0900-\u097f]', claim['hi']):
            raise ValidationError('Hindi narration must contain Devanagari text.')
        if pack['language'] == 'hi-en' and not re.search('[A-Za-z]', claim['hi']):
            raise ValidationError('Hinglish scenes must include Hindi and English text.')
        if pronunciations:
            from .narration import pronunciation_text
            pronunciation_text(claim['hi'],pronunciations)
        if 'beats' in claim:
            beats = claim['beats']
            if not isinstance(beats, list) or not 1 <= len(beats) <= 8:
                raise ValidationError('Provide one to eight narration beats per scene.')
            for beat in beats:
                if not isinstance(beat, dict) or set(beat) != {'hi','en','label'}:
                    raise ValidationError('Each beat needs narration, translation and a visual label.')
                for key, limit in [('hi',600),('en',600),('label',64)]:
                    text(beat[key],key,limit)
            if any(' '.join(b[key] for b in beats) != claim[key] for key in ('hi','en')):
                raise ValidationError('Beat text must exactly match the reviewed scene text.')
        if claim['classification'] not in {'established','disputed','legend'}:
            raise ValidationError('Claims must distinguish established, disputed and legendary material.')
        refs = claim['source_ids']
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) for x in refs) or len(set(refs)) != len(refs) or not set(refs) <= source_ids:
            raise ValidationError('Claim contains missing, duplicate or unknown evidence references.')
    if require_review:
        review = pack.get('review')
        if not isinstance(review, dict) or review.get('digest') != digest(pack) or review.get('approved') is not True:
            raise ValidationError('Review is missing or stale; review the exact current research before production.')
        text(review.get('reviewer'), 'Reviewer', 200)
        text(review.get('notes'), 'Review notes', 1000)
        try:
            if datetime.fromisoformat(review['at']).tzinfo is None:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            raise ValidationError('Review must record a timestamp with timezone.') from None
    return deepcopy(pack)


def approve(pack, reviewer, notes):
    result = validate(pack, require_review=False)
    result['review'] = {'approved': True, 'reviewer': text(reviewer,'Reviewer',200),
                        'notes': text(notes,'Notes',1000), 'at': datetime.now(timezone.utc).isoformat(),
                        'digest': digest(result)}
    return validate(result)


def compile_script(pack):
    pack = validate(pack)
    scenes = []
    prefixes = {'established': ('',''), 'disputed': ('यह दावा विवादित है। ', 'Disputed claim: '),
                'legend': ('यह एक लोककथा है, प्रमाणित तथ्य नहीं। ', 'Legend, not an established fact: ')}
    for claim in pack['claims']:
        hi, en = prefixes[claim['classification']]
        scene = {**deepcopy(claim), 'hi': hi+claim['hi'], 'en': en+claim['en']}
        if 'beats' in scene:
            scene['beats'][0]['hi'] = hi+scene['beats'][0]['hi']
            scene['beats'][0]['en'] = en+scene['beats'][0]['en']
        if pack.get('pronunciations'):
            from .narration import pronunciation_text
            scene['spoken_hi'] = pronunciation_text(scene['hi'],pack['pronunciations'])
            for beat in scene.get('beats',[]):
                beat['spoken_hi'] = pronunciation_text(beat['hi'],pack['pronunciations'])
        scenes.append(scene)
    return {'version':1, 'title':pack['title'], 'series':pack['series'], 'research_digest':digest(pack),
            'review':pack['review'], 'sources':pack['sources'], 'scenes':scenes,
            **({'pronunciation_phonemes':{pack['pronunciations'][key]:value for key,value in pack['phonemes'].items()}} if pack.get('phonemes') else {}),
            **({'language':'hi-en'} if pack['language']=='hi-en' else {})}
