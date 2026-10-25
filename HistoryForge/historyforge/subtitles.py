"""English sentence cues aligned within measured narration scenes."""
import math
import re
import textwrap
from .research import ValidationError


def stamp(seconds):
    milliseconds = round(seconds*1000)
    hours, rest = divmod(milliseconds,3600000)
    minutes, rest = divmod(rest,60000)
    seconds, ms = divmod(rest,1000)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def cues_for(text, start, duration):
    if not math.isfinite(duration) or duration <= 0 or not math.isfinite(start) or start < 0:
        raise ValidationError('Subtitle timing must be positive and finite.')
    lines = textwrap.wrap(text,width=44,break_long_words=False,break_on_hyphens=False)
    groups = ['\n'.join(lines[i:i+2]) for i in range(0,len(lines),2)]
    if not groups:
        raise ValidationError('Subtitle text is empty.')
    total = sum(len(group) for group in groups)
    offset = start
    cues = []
    for group in groups:
        length = duration*len(group)/total
        cues.append({'start':round(offset,3),'end':round(offset+length,3),'text':group})
        offset += length
    return cues


def srt(cues):
    return '\n\n'.join(f'{i}\n{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}' for i,c in enumerate(cues,1))+'\n'
