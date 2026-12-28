"""Match large numerical tables without retaining their cell values or labels."""
from collections import Counter
from hashlib import sha256
import re

_VALUE = re.compile(r'(?<![a-zA-Z0-9_.])([+-]?(?:\d{1,9}(?:\.\d{1,10})?|\.\d{1,10}))(?![a-zA-Z0-9_.])', re.ASCII)
_INDIVIDUAL = re.compile(
    r'\b(?:patient|subject|participant|individual|case|person|child|donor|proband)\s*'
    r'(?:#|no\.?\b|number\b|id\b|identifier\b|\d+\b|[a-z]\b)|'
    r'\b(?:case (?:report|series)|individual (?:data|patient|participant)|patient.level)\b', re.I)
_HEADER = re.compile(r'^(?:patients?|subjects?|participants?|cases?|id|initials|birth date|date of birth)$',re.I)
_WORD = re.compile(r'(?<![a-z])asthma',re.I)
_VERSION = re.compile(r'\b(?:retract(?:ed|ion)|corrigendum|erratum|expressions? of concern|addendum|'
                      r'correction (?:to|for)|withdrawal (?:of|notice)|publisher.s note)\b',re.I)
_FILES = re.compile(r'\.(?:xlsx?|xls[mb]|csv|tsv|ods|tab|numbers)$',re.I)
_RISK = re.compile(r'\b(?:IPD|genome|genetic|genes?|proteins?|sequence|RNA|DNA|mice|murine|'
                   r'raw|datasets?|individual|identifiers?|donors?|records?|participants? ID|'
                   r'patient.level|cell lines?|participant.level|animal|microarray|expression|omics)\b',re.I)
_GROUP = re.compile(r'\b(?:meta.analysis|aggregate|pooled|regression|confidence intervals?|'
                    r'treatment groups?|summary statistics|adjusted odds ratios?|'
                    r'random.effects|baseline characteristics|sensitivity analys[ie]s)\b',re.I)
_HREF = '{http://www.w3.org/1999/xlink}href'


def text(node):
    return ' '.join(''.join(node.itertext()).split()) if node is not None else ''


def number(value):
    value=value.lstrip('+')
    negative=value.startswith('-')
    before,_,after=value.lstrip('-').partition('.')
    after=after.rstrip('0')
    normalized=(before.lstrip('0') or '0')+('.'+after if after else '')
    return ('-' if negative and normalized!='0' else '')+normalized


def digest(tokens):
    return sha256('\n'.join(tokens).encode('ascii')).hexdigest()


def fingerprint(wrap):
    # Require a labeled, repeated row structure with a substantial numeric payload.
    if _INDIVIDUAL.search(text(wrap.find('caption'))):
        return 'individual_cue'
    headers=[text(h) for h in wrap.findall('.//thead//th')]
    if any(_HEADER.fullmatch(v) or _INDIVIDUAL.search(v) for v in headers):
        return 'individual_cue'
    rows=wrap.findall('.//tbody/tr')
    if len(rows)>500:
        return 'long_table'
    if len(rows)<4:
        return 'few_rows'
    values=[]
    blocks=[]
    labels=0
    for row in rows:
        cells=[e for e in row if e.tag in ('th','td')]
        if not cells:
            continue
        stub=text(cells[0])
        if _INDIVIDUAL.search(stub) or _HEADER.fullmatch(stub):
            return 'individual_cue'
        if re.search(r'[^\W\d_]{2}',stub):
            labels+=1
        numbers=[]
        for cell in cells[1:]:
            if any(n.tag in ('sup','sub','xref','inline-formula','graphic','break','br')
                   or str(n.tag).endswith('}math') for n in cell.iter()):
                continue
            v=text(cell).replace('−','-').replace('–',' ')
            if len(v)>100 or len(re.findall('[a-zA-Z]',v))>6:
                continue
            numbers.extend(number(m[1]) for m in _VALUE.finditer(v))
        if numbers:
            blocks.append('|'.join(numbers))
            values.extend(numbers)
    if labels<3 or len(blocks)<4 or len(values)<24:
        return 'few_values'
    distinct=set(values)
    if len(distinct)<16 or len([x for x in distinct if '.' in x])<6:
        return 'low_diversity'
    return [len(blocks),len(values),len(distinct),digest(blocks),digest(sorted(values))]


def scan(root, eligible):
    out={'screened':0,'omitted':{},'signatures':[],'table_terms':[]}
    title=text(root.find('front/article-meta/title-group'))
    out['editorial_title']=bool(_VERSION.search(title))
    out['linked_actions']=sum(bool(re.search('retract|correct|errat|concern|withdraw',x.get('related-article-type',''),re.I))
                              for x in root.findall('.//related-article'))
    sheets={}
    for tag in ('supplementary-material','inline-supplementary-material','media'):
        for element in root.iter(tag):
            name=element.get(_HREF,'')
            if not _FILES.search(name):
                continue
            context=text(element)
            if not eligible or _RISK.search(context):
                level='excluded_cue'
            elif _GROUP.search(context):
                level='aggregate_cue'
            else:
                level='unclear'
            sheets[name]=level
    out['sheet_links']=dict(Counter(sheets.values()))
    if not eligible:
        return out
    skipped=Counter()
    for ix,wrap in enumerate(root.iter('table-wrap'),1):
        out['screened']+=1
        if _WORD.search(text(wrap)):
            out['table_terms'].append(ix)
        fp=fingerprint(wrap)
        if isinstance(fp,str):
            skipped[fp]+=1
        else:
            out['signatures'].append([ix,*fp])
    out['omitted']=dict(skipped)
    return out
