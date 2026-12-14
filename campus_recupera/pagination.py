"""Bounded offset pages with a stable order and an insertion snapshot."""
import re
import unicodedata
from datetime import datetime, timezone


def normalize_text(value):
    return ''.join(c for c in unicodedata.normalize('NFD', value)
                   if not '\u0300' <= c <= '\u036f').lower().strip()


def normalize_location(value):
    return re.sub(r'\s+', ' ', re.sub(r'\bno\.?\s*', '', normalize_text(value))).strip()


def page_options(page=1, page_size=100, snapshot=None):
    from .service import DomainError
    values = []
    for name, value, maximum in [('page', page, 1_000_000), ('page_size', page_size, 100)]:
        if isinstance(value, bool) or not re.fullmatch(r'[0-9]{1,7}', str(value)) or not 1 <= int(value) <= maximum:
            raise DomainError(f'{name}: entero entre 1 y {maximum}')
        values.append(int(value))
    if snapshot is None:
        snapshot = datetime.now(timezone.utc).isoformat()
    try:
        if not isinstance(snapshot, str) or len(snapshot) > 40:
            raise ValueError()
        parsed = datetime.fromisoformat(snapshot)
        if parsed.tzinfo is None or parsed.utcoffset().total_seconds() != 0:
            raise ValueError()
        # Canonical format matches persisted timestamps and keeps SQL comparisons portable.
        snapshot = parsed.astimezone(timezone.utc).isoformat()
    except (ValueError, TypeError, OverflowError):
        raise DomainError('snapshot inválido') from None
    return *values, snapshot


def page_metadata(page, page_size, total, snapshot):
    total_pages = max(1, (total + page_size - 1) // page_size)
    return {'page': min(page, total_pages), 'page_size': page_size,
            'total': total, 'total_pages': total_pages, 'snapshot': snapshot}


def search_value(value, name, limit):
    from .service import DomainError
    if not isinstance(value, str) or len(value) > limit:
        raise DomainError(f'{name}: texto de hasta {limit} caracteres')
    return value.strip()


def contains_pattern(value):
    return '%' + value.replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'


def normalized_sql(db, field, *, location=False):
    from .database import PostgresConnection
    if not isinstance(db, PostgresConnection):
        return f'dq_location({field})' if location else f'dq_normalize({field})'
    expr = f"lower(regexp_replace(normalize({field}, NFD), U&'[\\0300-\\036f]', '', 'g'))"
    if location:
        expr = f"regexp_replace(regexp_replace({expr}, '\\mno\\.?\\s*', '', 'g'), '\\s+', ' ', 'g')"
    return f'trim({expr})'
