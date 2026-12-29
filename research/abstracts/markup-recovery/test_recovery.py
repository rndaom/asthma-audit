"""Small synthetic controls for inequalities and occurrence accounting."""
import unittest

from check import OK, clean, extra, match_reviews, screen, text


class Recovery(unittest.TestCase):
    def test_intervening_inequality(self):
        for symbol in ("<", "&lt;"):
            s = f"P {symbol} .01, OR 2.1 (95% CI 1.0–1.7).<h4>Conclusion</h4>"
            self.assertFalse(list(screen(text(s))))
            self.assertEqual(list(screen(clean(s))), [("OR", "2.1", "1.0", "1.7", "above")])

    def test_duplicate_and_grouped_number(self):
        v = "RR 4.5 (95% CI 1.3–2,100)"
        x = list(screen(v))
        self.assertEqual(x, [("RR", "4.5", "1.3", "2100", OK)])
        self.assertEqual(list(extra(x, screen(v + " " + v))), [(2, x[0])])
        with self.assertRaises(ValueError):
            list(extra(x + x, x))

    def test_review_occurrence(self):
        row = dict(source="MED", id="1", position="1", check="below")
        note = dict(row, level="abstract", scope="adjacent", record_url="https://a",
                    evidence_url="https://b")
        match_reviews([row], [note])
        for bad in ([], [note, note], [dict(note, position="2")]):
            with self.assertRaises(ValueError):
                match_reviews([row], bad)


if __name__ == "__main__":
    unittest.main()
