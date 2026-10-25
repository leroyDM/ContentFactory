"""Mixed-language phonemes retain one narrator across Hindi/English switches."""
import math
import re
from .research import ValidationError

VOICES = ('Aman','hm_omega','hm_psi')
IPA_CHARS = set('abcdefghijklmnopqrstuvwxyzɑɐɒæəɚɛɜɪɔʊʌɾɹʃʒʈɖŋɲθðʰˈˌː ')


def speech_pauses(style):
    """Control added spacing only; leave speech samples and natural breaths intact."""
    if style == 'standard':
        return {'sentence_pause':0.16,'clause_pause':0.06,'lead':0.06,'tail':0.12}
    if style == 'compact':
        return {'sentence_pause':0.10,'clause_pause':0.04,'lead':0.02,'tail':0.03}
    raise ValidationError('Choose a supported pause style: standard or compact.')


def validate_phonemes(value):
    if not isinstance(value,str) or not 1 <= len(value) <= 120 or not value.strip() or set(value)-IPA_CHARS:
        raise ValidationError('Pronunciation phonemes must be bounded supported IPA text.')
    return value


def reviewed_phonemes(text, overrides, tokenizer):
    """Keep Hindi G2P around exact reviewed words; no language-switch flags."""
    pattern = r'(?<![\u0900-\u097f])('+'|'.join(re.escape(k) for k in sorted(overrides,key=len,reverse=True))+r')(?![\u0900-\u097f])'
    parts = re.split(pattern,text)
    result = ' '.join(overrides[part] if i%2 else tokenizer.phonemize(part,lang='hi')
                      for i,part in enumerate(parts) if part.strip())
    if hasattr(tokenizer,'vocab') and any(ch not in tokenizer.vocab for value in overrides.values() for ch in value):
        raise ValidationError('Installed voice tokenizer cannot represent the reviewed phonemes.')
    return result


def speech_voice(value):
    if value not in VOICES:
        raise ValidationError('Choose Aman. Legacy hm_omega/hm_psi are retained for existing-run compatibility.')
    return value


def pronunciation_text(value, pronunciations):
    """Apply only reviewed English-to-Devanagari pronunciation spellings."""
    if not pronunciations:
        return value
    pattern = r'(?<![A-Za-z])('+'|'.join(re.escape(k) for k in sorted(pronunciations,key=len,reverse=True))+r')(?![A-Za-z])'
    aliases = {key.lower():spelling for key,spelling in pronunciations.items()}
    result = re.sub(pattern,lambda m:aliases[m.group().lower()],value,flags=re.IGNORECASE)
    if re.search('[A-Za-z]',result):
        raise ValidationError('Every English word needs a reviewed pronunciation spelling.')
    return result


def speech_speed(value):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0.8 <= value <= 1.4:
        raise ValidationError('Speech speed must be a finite number between 0.8 and 1.4.')
    return float(value)


def phonemes_for(text, tokenizer):
    parts = re.split(r"([A-Za-z]+(?:[ '\-]+[A-Za-z]+)*)", text)
    return ' '.join(tokenizer.phonemize(part.strip(), lang='en-us' if index % 2 else 'hi')
                    for index,part in enumerate(parts) if part.strip())
