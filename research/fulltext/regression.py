"""Matched regression cells in rectangular JATS tables."""
import math
import re
import unicodedata

_ALT = re.compile(
    r"\b(?:standardi[sz]ed|standardization|standardisation|std\.? beta|standard beta|scaled|per (?:sd|standard deviation|\d+)|"
    r"likelihood[ -]ratio|lrt|score test|log[ -]?rank|bootstrap\w*|permutation\w*|"
    r"omnibus|global p|trend|interaction\w*|heterogeneity|fdr|q[ -]?value|adj\.? p|p for |p[ -]?value adjusted|"
    r"multiplicity|multiple (?:testing|comparisons)|bonferroni|benjamini|"
    r"one[ -](?:tailed|sided)|adjusted p|corrected p|p[ -]?(?:value )?adjusted|"
    r"exact test|fisher|bayesian|posterior|survey|pooled|meta[ -]analysis|"
    r"chi[ -]?squared? test|anova|spearman|pearson|correlation\w*|"
    r"univaria\w* and multivaria\w*|crude and adjusted)\b"
)
_LINEAR = re.compile(r"\b(?:linear|ols|least squares|mixed|t[ -]?test|student)\b")
_LOG = re.compile(r"\b(?:logistic|logit|cox|proportional hazards)\b")
_NUM = r"[+-]?(?:\d{1,12}(?:\.\d{1,14})?|\.\d{1,14})"
_PAIR = re.compile(rf"({_NUM})\s*(?:\(\s*({_NUM})\s*\)|±\s*({_NUM}))")
_SINGLE = re.compile(_NUM)
_RATIO = re.compile(rf"({_NUM})(?:\s*[\[(]\s*{_NUM}\s*(?:-|–|,|to)\s*{_NUM}\s*[]\)])?")
_SE = r"(?:s\.?\s*e\.?|std\.? error|standard error)"
_B = r"(?:β|beta|b|coefficients?|coef\.?|estimate|regression coefficients?|regression estimate|parameter estimate)"
_FIELDS = re.compile(
    rf"(?:(?P<pair>{_B}\s*(?:\(\s*{_SE}\s*\)|±\s*{_SE}))"
    rf"|(?P<b>{_B})|(?P<se>{_SE})"
    r"|(?P<ratio>(?:exp\s*\(b\)|a?or|a?hr|odds ratio|hazard ratio)(?:\s*\(?95\s*%\s*(?:ci|confidence interval)\)?)?)"
    r"|(?P<p>p(?:[ -]?value)?|sig\.?|pr\s*>\s*\|z\|)"
    r"|(?P<stat>[zt](?:[ -]?(?:value|statistic))?)"
    r"|(?P<wald>wald(?: chi[ -]?(?:square|2)| χ2)?))$"
)

def _text(cell):
    s = unicodedata.normalize("NFKC", "".join(cell.itertext())).lower()
    return " ".join(s.replace("−", "-").split())

def _headers(rows):
    # Expand only the column headings. Body coordinates always refer to XML.
    if not 1 <= len(rows) <= 3:
        return []
    grid = {}
    for i, row in enumerate(rows):
        j = 0
        for c in row:
            if c.tag not in ("td", "th"):
                return []
            while (i, j) in grid:
                j += 1
            h, w = c.get("rowspan", "1"), c.get("colspan", "1")
            if h not in ("1","2","3") or not re.fullmatch(r"[1-9]\d?", w):
                return []
            h, w = int(h), int(w)
            if i+h > len(rows) or j+w > 100:
                return []
            value = _text(c)
            for y in range(i, i+h):
                for x in range(j, j+w):
                    if (y, x) in grid:
                        return []
                    grid[y, x] = value if y == i else ""
            j += w
    width = max((x for _, x in grid), default=-1)+1
    if len(grid) != width*len(rows):
        return []
    return [" ".join(filter(None, (grid[i,j] for i in range(len(rows)))))
            for j in range(width)]

def _groups(headers):
    groups = {}
    duplicate = set()
    for j, title in enumerate(headers):
        if len(title) > 160:
            return {}
        for start in [0] + [m.end() for m in re.finditer(" ", title)]:
            m = _FIELDS.fullmatch(title, start)
            if m:
                key = title[:start].strip()
                g = groups.setdefault(key, {})
                if m.lastgroup in g:
                    duplicate.add(key)
                g[m.lastgroup] = j
                break
    return {k:g for k,g in groups.items() if k not in duplicate
            and (("pair" in g and "b" not in g and "se" not in g)
                 or ("pair" not in g and "b" in g and "se" in g))}

def _bounds(s):
    x = float(s)
    half = 0.5 * 10**(-len(s.partition(".")[2]))
    return x, x-half, x+half

def _apart(lo, hi, a, b):
    return hi < a-1e-12 or lo > b+1e-12

def _check(cells, g, zmode, headers):
    if "pair" in g:
        match = _PAIR.fullmatch(cells[g["pair"]])
        if not match:
            return []
        b, se = match[1], match[2] or match[3]
    else:
        b, se = cells[g["b"]], cells[g["se"]]
        if not (_SINGLE.fullmatch(b) and _SINGLE.fullmatch(se)):
            return []
    b, bl, bh = _bounds(b)
    se, sl, sh = _bounds(se)
    if sl <= 0:
        return []
    zlo = min(bl/sl, bl/sh)
    zhi = max(bh/sl, bh/sh)
    amin = 0 if zlo <= 0 <= zhi else min(abs(zlo),abs(zhi))
    amax = max(abs(zlo),abs(zhi))
    out = []
    if "ratio" in g:
        m = _RATIO.fullmatch(cells[g["ratio"]])
        if m:
            ratio, lo, hi = _bounds(m[1])
            if lo > 0:
                out.append(("ratio","beta_exp",[b,se,ratio],
                            _apart(bl,bh,math.log(lo),math.log(hi))))
    if "stat" in g:
        s = cells[g["stat"]]
        if _SINGLE.fullmatch(s):
            stat, lo, hi = _bounds(s)
            out.append(("stat","beta_stat",[b,se,stat],_apart(zlo,zhi,lo,hi)))
        zmode = bool(re.search(r"(?:^| )z(?:[ -]?(?:value|statistic))?$",headers[g["stat"]]))
    if zmode and "p" in g and _SINGLE.fullmatch(cells[g["p"]]):
        p, lo, hi = _bounds(cells[g["p"]])
        if 0 <= p <= 1 and hi-lo <= .11:
            pmin = math.erfc(amax / math.sqrt(2))
            pmax = math.erfc(amin / math.sqrt(2))
            # Require a further twofold separation even after rounding.
            if pmax*2 < lo-1e-12 or pmin > 2*hi+1e-12:
                out.append(("p","beta_wald_p",[b,se,p,pmin,pmax],True))
            else:
                out.append(("p","beta_wald_p",[b,se,p,pmin,pmax],False))
    return out

def scan(root):
    """Return the number of tested row-by-heading groups and suspect relations."""
    checked = 0
    flags = []
    for ti, wrap in enumerate(root.findall(".//table-wrap"), 1):
        tables = wrap.findall(".//table")
        if len(tables) != 1 or wrap.find(".//table-wrap") is not None:
            continue
        table = tables[0]
        heads = table.findall("thead/tr")
        rows = table.findall(".//tr")
        if not heads and rows and rows[0].find("th") is not None:
            heads = rows[:1]
        headers = _headers(heads)
        if not headers:
            continue
        groups = _groups(headers)
        if not groups:
            continue
        context = " ".join(headers + [_text(x) for tag in ("caption","table-wrap-foot")
                                      for x in wrap.findall(tag)])
        if _ALT.search(context):
            continue
        linear = bool(_LINEAR.search(context))
        log = bool(_LOG.search(context))
        for ri, row in enumerate(rows,1):
            if row in heads or len(row) != len(headers):
                continue
            if any(c.tag not in ("td","th") or c.get("colspan","1")!="1"
                   or c.get("rowspan","1")!="1" for c in row):
                continue
            cells = [_text(c) for c in row]
            if _ALT.search(cells[0]) or any(len(c)>500 for c in cells):
                continue
            for g in groups.values():
                if "ratio" in g and linear:
                    continue
                zmode = (not linear and (log or "ratio" in g)) or "wald" in g
                result = _check(cells,g,zmode,headers)
                checked += bool(result)
                for target, rule, numbers, fail in result:
                    if fail:
                        flags.append(dict(table=ti,row=ri,col=g[target]+1,
                                          rule=rule,numbers=numbers))
    return checked, flags
