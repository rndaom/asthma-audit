"""Conservative table-only checks for reported probabilities, correlations and paired SDs."""
import re

_PRIVATE = re.compile(
    r"\b(?:case (?:series|report|presentation)|individual (?:level|data)|patient.level|"
    r"(?:individual|each) (?:patients?|participants?|subjects?|cases?)|"
    r"(?:patient|case|participant|subject|child|record|donor) (?:id|no|number|[0-9]+))\b", re.I
)
_ID = re.compile(r"(?:id|identifier|name|initials|mrn|patient|subject|participant|case|child|donor|person)", re.I)
_NUMBER = r"[+-]?(?:[0-9]{1,10}(?:\.[0-9]{1,12})?|\.[0-9]{1,12})"
_STAT = re.compile(
    rf"(?:(p(?:[ -]?value)?|r|rho|ρ)\s*=\s*)?({_NUMBER})\s*[*]{{0,3}}", re.I
)
_P = re.compile(r"p[ -]?value[s]?", re.I)
_R = re.compile(r"(?:pearson|spearman)(?:['’]s)? (?:r|rho|ρ|correlation(?: coefficient)?)|correlation coefficient", re.I)
_CORR_CONTEXT = re.compile(r"\b(?:correlations?|correlated|spearman|pearson|relationships?)\b", re.I)
_PAIR = re.compile(rf"({_NUMBER})\s*±\s*({_NUMBER})")
_SD = re.compile(r"mean\s*±\s*sd", re.I)
_VISIT = re.compile(r"visit 2|second visit|follow[ -]?up|after|post[ -]?treatment", re.I)
_BASE = re.compile(r"baseline(?: visit)?|visit 1|first visit|before|pre[ -]?treatment", re.I)
_CHANGE = re.compile(r"(?:Δ\s*)?change(?: \((?:v2-v1|visit 2-visit 1)\))?", re.I)


def _text(cell):
    # Flattened exponents or stacked values can produce spurious outliers.
    if any(node.tag in ('sup', 'sub', 'break', 'br', 'xref', 'inline-formula', 'graphic')
           or str(node.tag).endswith('}math') for node in cell.iter()):
        return ''
    text = ' '.join(''.join(cell.itertext()).replace('−', '-').split())
    return text if len(text) <= 200 else ''


def _kind(label, corr, p_context):
    if _P.fullmatch(label) or (label.lower() == 'p' and p_context):
        return 'p'
    if _R.fullmatch(label) or (corr and label in ('r', 'ρ', 'rho')):
        return 'r'
    return None


def _half_unit(token):
    return 0.5 * 10 ** -len(token.partition('.')[2])


def _change(values):
    parts = [_PAIR.fullmatch(s) for s in values]
    if not all(parts):
        return None
    means, sds = zip(*(p.groups() for p in parts))
    if any('.' not in s or len(s.partition('.')[2]) < 2 or float(s) <= 0 for s in sds):
        return None
    a, b, delta = map(float, means)
    if abs((b - a) - delta) > sum(map(_half_unit, means)) + 1e-10:
        return None
    x, y, z = map(float, sds)
    dx, dy, dz = map(_half_unit, sds)
    gap = abs(x - y)
    close = abs(z - gap) <= dx + dy + dz + 1e-10
    bound = 1 - ((z + dz)**2 - max(0, gap - dx - dy)**2) / (2 * (x - dx) * (y - dy))
    return [x, y, z], close and bound >= .995


def scan(root):
    checked, flags = 0, []
    for table, wrap in enumerate(root.findall('.//table-wrap'), 1):
        tables = wrap.findall('.//table')
        if len(tables) != 1 or wrap.find('.//table-wrap') is not None:
            continue
        rows = []
        for tr in tables[0].iter('tr'):
            cells = [x for x in tr if x.tag in ('th', 'td')]
            simple = all(x.get('colspan', '1') == x.get('rowspan', '1') == '1' for x in cells)
            rows.append(([_text(x) for x in cells], simple))
        if not rows:
            continue
        header, simple_header = rows[0]
        if any(_ID.fullmatch(s) for s in header):
            continue
        caption = wrap.find('caption')
        context = ' '.join(' '.join(v) for v, _ in rows[:4])
        if caption is not None:
            context += ' ' + ''.join(caption.itertext())[:500]
        if _PRIVATE.search(context):
            continue
        corr = bool(_CORR_CONTEXT.search(context))
        p_context = corr or bool(re.search(r'\b(?:test|anova|difference|comparison|significance|t|z|f|or|hr|ci|mean|sd|median)\b|±', context, re.I))
        cols = [_kind(v, corr, p_context) for v in header] if simple_header else []
        paired = False
        matches = []
        sd = any(_SD.fullmatch(s) for v, _ in rows[:4] for s in v)
        for row, (values, simple) in enumerate(rows, 1):
            if not values:
                continue
            if sd and row <= 4 and len(values) >= 3:
                names = values if len(values) == 3 else values[1:4]
                if _BASE.fullmatch(names[0]) and _VISIT.fullmatch(names[1]) and _CHANGE.fullmatch(names[2]):
                    paired = True
            if paired and simple and len(values) >= 4:
                change = _change(values[1:4])
                if change:
                    checked += 1
                    numbers, close = change
                    if close:
                        matches.append(dict(table=table, row=row, col=4,
                                            rule='paired_sd_pattern', numbers=numbers))
            kind = _kind(values[0], corr, p_context)
            start = 1
            if not kind and len(values) >= 3 and not simple and corr:
                kind = _kind(values[1], corr, p_context)
                start = 2
            for index, value in enumerate(values):
                col_kind = cols[index] if simple and len(values) == len(cols) and row > 1 else None
                row_kind = kind if index >= start else None
                if not (col_kind or row_kind or '=' in value):
                    continue
                match = _STAT.fullmatch(value)
                if not match:
                    continue
                explicit, raw = match.groups()
                if explicit:
                    measure = 'p' if explicit.lower().startswith('p') else 'r'
                    if measure == 'r' and not corr:
                        continue
                elif col_kind and row_kind and col_kind != row_kind:
                    continue
                else:
                    measure = row_kind or col_kind
                    if '.' not in raw:
                        continue
                number = float(raw)
                checked += 1
                if number > 1 or number < (-1 if measure == 'r' else 0):
                    flags.append(dict(table=table, row=row, col=index + 1,
                                      rule='p_range' if measure == 'p' else 'correlation_range',
                                      numbers=[number]))
        if len({tuple(f['numbers']) for f in matches}) >= 3:
            flags.extend(matches)
    return checked, flags
