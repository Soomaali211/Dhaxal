import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from presenter import build_result, visible_fields, text_report
from i18n import LANGS, HEIRS, T, STATUS, STAT, WHY, BLOCK

def st(counts, gender="M", **kw):
    d = {"counts": counts, "gender": gender, "gross": 10000, "funeral": 0, "debts": 0, "bequest": 0,
         "treasury": False, "agnates": False}; d.update(kw); return d

class P(unittest.TestCase):
    def test_every_entered_heir_listed_even_blocked(self):
        v = build_result(st({"SON": 1, "FULL_BRO": 2, "WIFE": 1}), "so")
        codes = [r["code"] for r in v["rows"]]
        self.assertEqual(set(codes), {"SON", "FULL_BRO", "WIFE"})
        bro = [r for r in v["rows"] if r["code"] == "FULL_BRO"][0]
        self.assertTrue(bro["blocked"]); self.assertEqual(bro["fraction"], "0")
    def test_amounts_sum_to_net(self):
        v = build_result(st({"SON": 2, "DAUGHTER": 1}, gross=100), "en")
        total = sum(float(r["amount"].replace(",", "")) for r in v["rows"])
        self.assertAlmostEqual(total, 100.0, places=2)
    def test_no_floats_shown_as_fractions(self):
        v = build_result(st({"HUSBAND": 1, "DAUGHTER": 1}, "F"), "ar")
        self.assertEqual({r["code"]: r["fraction"] for r in v["rows"]}, {"HUSBAND": "1/4", "DAUGHTER": "3/4"})
    def test_review_levels(self):
        self.assertEqual(build_result(st({"DAUGHTER": 1}, agnates=None), "en")["level"], "review")
        self.assertEqual(build_result(st({"HUSBAND": 1}, "M"), "en")["level"], "error")
    def test_visible_fields_progressive_but_keeps_entered(self):
        s = st({"SON": 1, "FULL_BRO": 2})
        self.assertIn("FULL_BRO", visible_fields(s))      # entered value is never hidden
        self.assertNotIn("FULL_SIS", visible_fields(s))   # irrelevant and empty
        self.assertNotIn("HUSBAND", visible_fields(s)); self.assertIn("WIFE", visible_fields(s))
        self.assertIn("HUSBAND", visible_fields(st({}, "F")))
    def test_all_languages_complete(self):
        for table in (HEIRS, T, STATUS, STAT, WHY, BLOCK):
            for k, v in table.items(): self.assertEqual(len(v), 3, k)
    def test_report_all_langs(self):
        for lang in LANGS:
            s = st({"WIFE": 1, "FATHER": 1, "MOTHER": 1}); v = build_result(s, lang)
            self.assertIn("1/2", text_report(s, v, lang))
    def test_grandfather_case_explained(self):
        v = build_result(st({"TRUE_GF": 1, "FULL_BRO": 1}), "en")
        self.assertEqual(v["status_code"], "GRANDFATHER WITH SIBLINGS")
        self.assertTrue(all(r["fraction"] == "1/2" for r in v["rows"]))

if __name__ == "__main__":
    unittest.main()
