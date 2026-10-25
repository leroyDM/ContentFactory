"""Unicode-preserving series names that cannot introduce path components."""
import unicodedata

RESERVED = {'con','prn','aux','nul',*(f'com{i}' for i in range(1,10)),*(f'lpt{i}' for i in range(1,10))}


def slugify(value):
    if not isinstance(value,str) or not value.strip() or len(value)>200:
        raise ValueError('Name must contain 1–200 characters.')
    value=unicodedata.normalize('NFKC',value)
    if any(not (unicodedata.category(char)[0] in 'LMN' or char in '_-' or char.isspace()) for char in value):
        raise ValueError('Name contains a path separator or unsupported punctuation.')
    result='_'.join(value.strip().lower().split())
    if not result or len(result)>200 or result in RESERVED:
        raise ValueError('Name is blank, too long or reserved by Windows.')
    return result
