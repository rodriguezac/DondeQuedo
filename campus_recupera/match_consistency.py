"""Conservative checks of explicit report data, independent of model assertions.

These checks can discard a suggestion; they never prove ownership or authorize a return.
"""
import re
import unicodedata


def normalize(value):
    return ''.join(c for c in unicodedata.normalize('NFD',str(value)) if not unicodedata.combining(c)).casefold().strip()


def label_codes(report):
    # Only explicit label identifiers, never arbitrary capitalized names or inferred brands.
    text=report.get('description','')
    pattern=r'\betiqueta(?:\s+blanca)?\s+(?:(?:con\s+)?(?:las?\s+)?letras?\s+)?([A-Z0-9][A-Z0-9-]{1,15})\b'
    found=set()
    for match in re.finditer(pattern,text,re.I):
        prefix=normalize(text[max(0,match.start()-24):match.start()])
        if re.search(r'\b(sin|no tiene|no hay|no lleva)\s*$',prefix):continue
        code=match[1]
        if (code.isupper() or any(ch.isdigit() for ch in code)) and normalize(code) not in {'blanca','con','sin','negra','no','ilegible','visible','desconocida'}:
            found.add(code.upper())
    return found


def report_conflicts(source,candidate):
    reasons=[]
    categories=[normalize(r.get('category','')) for r in (source,candidate)]
    if all(c and c!='otros' for c in categories) and categories[0]!=categories[1]:
        reasons.append('Categorías específicas distintas en los reportes.')
    left,right=label_codes(source),label_codes(candidate)
    if len(left)==len(right)==1 and left!=right:
        reasons.append('Identificadores de etiqueta explícitos incompatibles.')
    return reasons
