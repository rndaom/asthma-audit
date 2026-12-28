"""Conservative checks of aggregate counts and percentages in JATS tables."""
import re

_INTEGER = r'(?:[0-9]{1,3}(?:,[0-9]{3}){1,3}|[0-9]{1,12})'
_PAIR = re.compile(
    rf'({_INTEGER})(?:\s*/\s*({_INTEGER}))?\s*\(\s*'
    r'([0-9]{1,4}(?:\.[0-9]{1,5})?)\s*(%?)\s*\)'
)
_GROUP = re.compile(rf'\bn\s*=\s*({_INTEGER})(?![\d,.])', re.I)
_LABEL = re.compile(r'\b(?:n(?:\s*/\s*n)?|no\.?|number|count|frequency)\s*[,;(\[]*%', re.I)
_SKIP = re.compile(
    r'weight(?:ing|ed|s)\b|standardi[zs]ed|adjusted|imput|survey design|'
    r'row\s*(?:%|percent)|percent(?:age)?s?\s+(?:by|across|within)\s+row|'
    r'case (?:report|series)|individual (?:patient|participant|subject)|'
    r'\b(?:patient|subject|participant|case)\s*(?:#|no\b|id\b|[0-9]+\b)|'
    r'\b(?:patient|subject|participant|case)\s+(?:identifier|[a-z]\b)', re.I
)
_LIMIT = re.compile(
    r'missing|available|unknown denominator|eligib|subset|subgroup|valid (?:n|responses)|'
    r'non[- ]?response|respondents|multiple (?:answer|response|choice)|'
    r'exclud|denominator|complete case|follow[- ]?up|among\b|only\b|'
    r'\b(?:mean|median|sd|iqr|range|rate|odds|ratio)\b', re.I
)


def _text(node):
    return ' '.join(''.join(node.itertext()).split())


def _integer(value):
    return int(value.replace(',', ''))


def _parse(cell):
    # Avoid joining footnote markers, superscripts or multiple observations.
    if any(x.tag not in ('bold', 'italic', 'named-content', 'styled-content')
           for x in cell.iter() if x is not cell):
        return None
    m = _PAIR.fullmatch(_text(cell))
    if not m:
        return None
    n, d, p, symbol = m.groups()
    return _integer(n), _integer(d) if d else None, p, bool(symbol)


def _bad(n, d, p):
    # Compare in integer units of the printed last decimal place.
    scale = 10 ** len(p.partition('.')[2])
    shown = int(p.replace('.', ''))
    error = 100*n*scale - shown*d
    return n > d or shown > 100*scale or 2*error < -d or error >= d


def _partition(data, candidates, groups):
    """Identify complete adjacent blocks, never search for fitting subsets."""
    block = []
    for i in list(data) + [None]:
        if i is not None and all((i, c) in candidates for c in groups):
            block.append(i)
            continue
        if 2 <= len(block) <= 30 and all(
            sum(candidates[r, c][0] for r in block) == d for c, d in groups.items()
        ):
            # Row percentages can also occur when column counts exhaust totals.
            totals = {r: sum(candidates[r, c][0] for c in groups) for r in block}
            if any(totals[r] and all(not _bad(candidates[r, c][0], totals[r],
                                             candidates[r, c][2]) for c in groups)
                   for r in block):
                block = []
                continue
            # Require a correctly printed nontrivial percentage in each column.
            if all(any(0 < candidates[r, c][0] < d and
                       not _bad(candidates[r, c][0], d, candidates[r, c][2])
                       for r in block) for c, d in groups.items()):
                yield from block
        block = []


def _checks(wrap):
    tables = wrap.findall('.//table')
    if len(tables) != 1 or wrap.find('.//table-wrap') is not None:
        return
    table = tables[0]
    rows = table.findall('.//tr')
    if not rows or _SKIP.search(' '.join(wrap.itertext())):
        return
    headers = table.findall('./thead/tr')
    heads = {id(r) for r in headers}
    bodies = {id(r) for r in table.findall('./tbody/tr') + table.findall('./tr')}
    if any(re.fullmatch(r'(?:patient|case|subject|participant|id|identifier)', _text(c), re.I)
           for row in headers for c in row):
        return
    simple = len(headers) == 1 and rows[0] is headers[0] and all(
        len(row) == len(headers[0]) and
        all(c.tag in ('td','th') and c.get('rowspan','1') == c.get('colspan','1') == '1'
            for c in row) for row in rows
    )
    notes = ' '.join(_text(e) for tag in ('caption', 'table-wrap-foot', 'thead')
                     for e in wrap.findall('.//' + tag))
    markers = set()
    groups = {}
    if simple:
        for j, cell in enumerate(headers[0], 1):
            title = _text(cell)
            if _LABEL.search(title):
                markers.add(j)
            nums = _GROUP.findall(title)
            if j > 1 and len(nums) == 1 and not _LIMIT.search(title):
                size = _integer(nums[0])
                if size > 1:
                    groups[j] = size
    declared = any(_LABEL.search(_text(e)) for tag in ('caption','table-wrap-foot')
                   for e in wrap.findall('.//' + tag))
    implicit = len(groups) >= 2 and not _LIMIT.search(notes) and not any(
        _LIMIT.search(_text(row[0])) or _GROUP.search(_text(row[0]))
        for row in rows[1:] if len(row)
    )
    candidates = {}
    data = []
    for i, row in enumerate(rows, 1):
        if id(row) in heads or id(row) not in bodies or len(row) < 2:
            continue
        data.append(i)
        label = _text(row[0])
        if not label or not re.search(r'[^\W\d_]', label) or row[0].find('.//xref') is not None:
            continue
        row_marker = _LABEL.search(label)
        for j, cell in enumerate(row, 1):
            if j == 1 or cell.tag != 'td':
                continue
            parsed = _parse(cell)
            if not parsed:
                continue
            n, d, p, symbol = parsed
            if not (symbol or row_marker or j in markers or declared):
                continue
            if d is not None:
                if d > 0:
                    yield i, j, 'fraction_percent', n, d, p
            elif implicit and j in groups:
                candidates[i, j] = parsed
    if implicit:
        for i in _partition(data, candidates, groups):
            for j, d in groups.items():
                n, _, p, _ = candidates[i, j]
                yield i, j, 'partition_percent', n, d, p


def scan(root):
    """Return the number of cells checked and numeric flags in document order."""
    checked = 0
    flags = []
    for t, wrap in enumerate(root.findall('.//table-wrap'), 1):
        for i, j, rule, n, d, p in _checks(wrap):
            checked += 1
            if _bad(n, d, p):
                flags.append(dict(table=t, row=i, col=j, rule=rule,
                                  numbers=[n, d, float(p)]))
    flags.sort(key=lambda f: (f['table'], f['row'], f['col']))
    return checked, flags
