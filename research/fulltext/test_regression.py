import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

if __package__:
    from .regression import scan
else:
    from regression import scan


def article(labels, cells, caption="Logistic regression", foot=""):
    wrap = ET.fromstring("<article><table-wrap><caption/><table><thead><tr/></thead>"
                         "<tbody><tr/></tbody></table><table-wrap-foot/></table-wrap></article>")
    wrap.find(".//caption").text = caption
    wrap.find(".//table-wrap-foot").text = foot
    for loc, tag, values in [("thead", "th", labels), ("tbody", "td", cells)]:
        for v in values:
            ET.SubElement(wrap.find(f".//{loc}/tr"),tag).text = v
    return wrap


class TestRegression(unittest.TestCase):
    def test_rounding(self):
        root = article(["OR (95% CI)", "P-value", "β (SE)"],
                       ["1.85 (1.2–2.2)", ".041", "0.62 (0.30)"])
        self.assertEqual(scan(root), (1, []))
        # The central value exp(0.62) rounds to 1.86, yet intervals overlap.
        root.find(".//tbody/tr/td").text = "1.70 (1.2–2.2)"
        n, flags = scan(root)
        self.assertEqual((n, flags[0]["rule"], flags[0]["col"]), (1, "beta_exp", 1))

    def test_negative_and_threshold(self):
        root = article(["B","S.E.","Exp(B)","Sig."], ["−.60",".10","0.55","<.001"])
        self.assertEqual(scan(root), (1, []))
        self.assertEqual(scan(article(["β (SE)", "p"], ["0.60 (0.13)", "0.000"])), (1, []))

    def test_linear(self):
        root = article(["Coefficient","Std. Error","t","P"], ["0.60","0.20","1.86",".16"],
                       "Linear regression")
        n, flags = scan(root)
        self.assertEqual((n, [f["rule"] for f in flags]), (1, ["beta_stat"]))
        self.assertEqual(scan(article(["B","SE","p"],["0.60","0.20",".10"],
                                      "Linear regression")), (0,[]))

    def test_alternatives(self):
        for label in ("Standardized beta", "P for trend", "Likelihood ratio test",
                      "Bonferroni correction", "Score test", "Adjusted p values"):
            self.assertEqual(scan(article(["B","SE","P"],["0.50",".10",".32"],foot=label)),(0,[]))
        for labels in (["β", "SE","p","p"], ["A β", "B SE", "p"], ["β","SD","p"]):
            self.assertEqual(scan(article(labels,[".50",".10",".32",".26"][:len(labels)])),(0,[]))

    def test_bad(self):
        for pair in ("inf (.12)", "0.20 (0.00)", "0.30 (−.10)", "Ref", "1 (1.2–1.7)", "1e99 (1)"):
            self.assertEqual(scan(article(["B (SE)", "P"], [pair, ".15"])), (0,[]))
        root = article(["B ± SE","P"], ["0.6 ± 0.10",".20"])
        root.find(".//th").set("colspan", "10000000")
        self.assertEqual(scan(root),(0,[]))

    def test_multiple(self):
        root = article(["B","SE","p","B","SE","p"],[".50",".10",".20",".50",".10",".000"],"Cox regression")
        head = ET.fromstring('<tr><th colspan="3">A</th><th colspan="3">B</th></tr>')
        root.find(".//thead").insert(0,head)
        n, flags = scan(root)
        self.assertEqual((n, len(flags)), (2,1))
        self.assertEqual((flags[0]["row"],flags[0]["col"]), (3,3))
        json.dumps(flags,allow_nan=False)

    def test_public(self):
        path = Path(__file__).resolve().parents[2]/".local"/"pollution.xml"
        if not path.exists():
            self.skipTest("Public example XML unavailable")
        n,flags = scan(ET.parse(path).getroot())
        self.assertEqual(n,6)
        self.assertEqual([(r["table"],r["row"],r["col"],r["rule"]) for r in flags],
                         [(2,3,3,"beta_wald_p"),(2,3,6,"beta_wald_p"),
                          (2,3,8,"beta_exp"),(2,3,9,"beta_wald_p")])
        json.dumps(flags,allow_nan=False)


if __name__ == "__main__":
    unittest.main()
