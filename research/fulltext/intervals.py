"""Conservative interval checks for aggregate results in JATS tables."""
import re

_RATIO = r'(?:[acum]?(?:or|hr|rr)|irr|odds ratio|hazard ratio|risk ratio|relative risk|incidence rate ratio)'
_SIGNED = r'(?:β|beta|b|coef(?:f(?:icient)?)?\.?|regression coefficient|(?:standardized |standardised |weighted )?mean difference|smd|wmd|md)'
_EFFECT = re.compile(r'(?:(?:slr|mlr|model [1-9]) *: *)?(?:(?:adjusted|unadjusted|crude|pooled|multivariable|univariable) )?(?:(?P<ratio>'+_RATIO+r')|'+_SIGNED+r')', re.I)
_CI = re.compile(r'95\s*%\s*(?:c\.?\s*i\.?s?|confidence intervals?)\b', re.I)
_P = re.compile(r'p(?:[ -]?value)?', re.I)
_ID = re.compile(r'\b(?:id|identifier|name|initials|mrn|dob|patients?|subjects?|participants?|persons?|cases?|child|proband|individuals?|donors?|sample|record)(?:\b|\d)', re.I)
_PRIVATE = re.compile(r'\b(?:case (?:series|reports?|presentation)|individual (?:patients?|participant|subjects?|cases?|level)|subject.level|person.level|individual.level|participant.level|patient.level|per.patient|each (?:patient|subject|participant|case)|(?:patient|case|subject|participant) (?:id|no|number))\b', re.I)
_OTHER = re.compile(r'one.tailed|meta[ -]?regression|bayesian|credible|posterior|pooled|risk difference|pairwise|multiplicity|comparison of groups|chi.square|fisher|anova|correlation|score test|benjamini|adjustment for multiple|moderation|heterogen|interaction|trend|adjusted p|p.adjusted|corrected p|one.sided|omnibus|global|multiple (?:tests|comparisons|testing)|bonferroni|fdr|q.value|likelihood ratio|bootstrap|permutation|exact test|log.rank|subgroup|meta.analysis|non.inferiority|equivalence|asymmetry|sensitivity analys|egger|holm|moderator|wald.*df|i[ ²2]+%', re.I)
_NUM = r'[+-]? *(?:[0-9]{1,6}(?:\.[0-9]{1,7})?|\.[0-9]{1,7})'
_PAIR = rf'({_NUM}) *(?:to|[-,;]) *({_NUM})'
_ONE = re.compile(rf'({_NUM})')
_LIMITS = re.compile(_PAIR, re.I)
_COMBINED = re.compile(rf'({_NUM}) *[\[(] *{_PAIR} *[\])]', re.I)
_PROB = re.compile(r'([<>≤≥]?) *([01](?:\.[0-9]{1,7})?|\.[0-9]{1,7})')
_DASH = str.maketrans('−‐‑–—', '-----')
_SCALE = 100_000_000


def _text(node):
    return ' '.join(''.join(node.itertext()).translate(_DASH).split())


def _fixed(token):
    """Exact center and rounding tolerance in units of 1e-8."""
    sign = -1 if token[0] == '-' else 1
    whole, _, frac = token.strip('+- ').partition('.')
    return sign * (int(whole or 0) * _SCALE + int(frac.ljust(8,'0'))), 5 * 10**(7-len(frac))


def _cell(node):
    if any(c.tag not in ('bold','italic','named-content','styled-content') for c in node.iter() if c is not node):
        return ''
    return _text(node).rstrip('* ').strip()


def _plain(row):
    return all(c.tag in ('th','td') and c.get('colspan','1') == c.get('rowspan','1') == '1' for c in row)


def _columns(labels):
    for i, label in enumerate(labels):
        has_ci = _CI.search(label)
        name = ' '.join(_CI.sub('',label).strip(' ,()[]:.-').split())
        effect = _EFFECT.fullmatch(name)
        if not effect:
            continue
        if has_ci:
            yield i, 1, bool(effect['ratio'])
        elif i+1 < len(labels) and _CI.fullmatch(labels[i+1].strip('()[] ')):
            yield i, 2, bool(effect['ratio'])


def _read(row, i, width):
    value = _cell(row[i])
    if width == 1:
        m = _COMBINED.fullmatch(value)
        if m:
            return m.groups()
    else:
        limits = _cell(row[i+1])
        if limits.startswith(('(', '[')) and limits.endswith((')', ']')):
            limits = limits[1:-1].strip()
        pair = _LIMITS.fullmatch(limits)
        if _ONE.fullmatch(value) and pair:
            return value, *pair.groups()


def _rule(nums, null, p):
    (x, dx), (lo, dl), (hi, dh) = nums
    if lo-dl > hi+dh:
        return 'ci_reversed'
    if x+dx < lo-dl or x-dx > hi+dh:
        return 'ci_outside'
    if not p or hi-dh <= lo+dl or not lo <= x <= hi:
        return None
    sign, value = p.groups()
    q, dq = _fixed(value)
    if q > _SCALE:
        return None
    # Withhold calls close to the null boundary or a conventional 5% cutoff.
    width = hi+dh - (lo-dl)
    inside = min(null-lo-dl,hi-dh-null)
    outside = max(lo-dl-null,null-hi-dh)
    small = (not sign and q+dq <= _SCALE//50) or (sign in ('<','≤') and 0 < q <= _SCALE//50)
    large = (not sign and q-dq >= _SCALE//10) or (sign in ('>','≥') and q >= _SCALE//10)
    if small and 10*inside > width:
        return 'ci_includes_null'
    if large and 10*outside > width:
        return 'ci_excludes_null'


def scan(root):
    checked, flags = 0, []
    for index, wrap in enumerate(root.findall('.//table-wrap'),1):
        tables = wrap.findall('.//table')
        if len(tables) != 1 or wrap.find('.//table-wrap') is not None:
            continue
        table = tables[0]
        head = table.find('thead')
        headers = list(head.iter('tr')) if head is not None else []
        if not headers:
            first = next(table.iter('tr'),None)
            if first is None:
                continue
            headers = [first]
        header = headers[-1]
        if any(c.get('rowspan','1') != '1' for r in headers for c in r) or not _plain(header) or not 2 <= len(header) <= 96:
            continue
        labels = [_text(c).rstrip('* ') for c in header]
        columns = list(_columns(labels))
        if not columns or not columns[0][0]:
            continue
        all_labels = [_text(c) for h in headers for c in h]
        caption = ' '.join(_text(c) for c in wrap.findall('./caption'))
        if any(_ID.search(s) for s in all_labels) or _PRIVATE.search(caption):
            continue
        rows = list(table.iter('tr'))
        start = rows.index(header)+1
        if any(c.get('rowspan','1') != '1' for r in rows[start:] for c in r[1:]):
            continue
        # Exclude subject-labelled rows even when the stub heading is blank.
        if any(len(r) and re.match(r'^(?:patient|case|subject|participant|individual|child|pt|study id|proband|donor|person)\s*#?[- ]?\d',_text(r[0]),re.I)
               for r in rows[start:]):
            continue
        pcol = None
        if len(columns) == 1 and len(headers) == 1 and not any(
                len(r) and all(c.tag == 'th' for c in r) for r in rows[start:]):
            i, width, _ = columns[0]
            notes = ' '.join(_text(f) for f in wrap.findall('./table-wrap-foot'))
            if (i == 1 and i+width == len(labels)-1 and _P.fullmatch(labels[-1])
                    and not _OTHER.search(' '.join([caption, *labels, notes]))
                    and not any(_P.fullmatch(s) for s in labels[:-1])
                    and header[-1].find('.//xref') is None):
                pcol = i+width
        for position in range(start,len(rows)):
            row = rows[position]
            if len(row) != len(labels):
                continue
            if not _plain(row):
                # A leading category may extend down. Ignore shorter continuation rows.
                stub = row[0]
                if (not _plain(row[1:]) or stub.get('colspan','1') != '1'
                        or not re.fullmatch('[1-9][0-9]{0,2}',stub.get('rowspan','1'))):
                    continue
            if any(c.tag not in ('td','th') for c in row):
                continue
            for i, width, ratio in columns:
                values = _read(row,i,width)
                if not values:
                    continue
                nums = [_fixed(v) for v in values]
                if ratio and any(x < 0 for x,_ in nums):
                    continue
                checked += 1
                p = None
                if pcol is not None and row[0].get('rowspan','1') == '1' and not _OTHER.search(_text(row[0])):
                    p = _PROB.fullmatch(_cell(row[pcol]))
                rule = _rule(nums, _SCALE if ratio else 0, p)
                if rule:
                    numbers = [n/_SCALE for n,_ in nums]
                    flag = dict(table=index,row=position+1,col=i+1,rule=rule,numbers=numbers)
                    if rule in ('ci_includes_null','ci_excludes_null'):
                        numbers.append(float(p[2]))
                        flag['detail'] = {'':'equal','<':'lt','≤':'le','>':'gt','≥':'ge'}[p[1]]
                    flags.append(flag)
    return checked,flags
