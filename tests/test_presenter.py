import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from presenter import build_result, visible_fields, text_report
from i18n import LANGS, HEIRS, T, STATUS, STAT, WHY, BLOCK

def st(counts, gender="M", **kw):
    d = {"counts": counts, "gender": gender, "gross": 10000, "funeral": 0, "debts": 0, "bequest": 0,
         "treasury": False, "agnates": False}; d.update(kw); return d

class P(unittest.TestCase):
    def test_fractional_heir_count_is_rejected(self):
        v = build_result(st({"SON": 1.5}), "so")
        self.assertFalse(v["ok"])
        self.assertEqual(v["level"], "error")
        self.assertEqual(v["status_code"], "INPUT ERROR")
        self.assertEqual(v["rows"], [])

    def test_negative_estate_stops_distribution(self):
        v = build_result(st({"SON": 1}, gross=-100), "so")
        self.assertFalse(v["ok"])
        self.assertEqual(v["level"], "error")
        self.assertEqual(v["status_code"], "INPUT ERROR")
        self.assertEqual(v["rows"], [])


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

class PerPerson(unittest.TestCase):
    CASE = {"WIFE": 2, "FATHER": 1, "MOTHER": 1, "SON": 5}
    def view(self, lang="en"): return build_result(st(self.CASE, gross=12000), lang)
    def test_every_person_listed_with_exact_share(self):
        v = self.view(); rows = {r["code"]: r for r in v["rows"]}
        self.assertEqual([p["label"] for p in rows["SON"]["persons"]], [f"Son {i}" for i in range(1, 6)])
        self.assertTrue(all(p["fraction"] == "13/120" and p["amount"] == "1,300.00" for p in rows["SON"]["persons"]))
        self.assertTrue(all(p["fraction"] == "1/16" and p["amount"] == "750.00" for p in rows["WIFE"]["persons"]))
        self.assertEqual(len(rows["FATHER"]["persons"]), 1)
    def test_all_person_amounts_add_up_to_net(self):
        v = self.view(); tot = sum(float(p["amount"].replace(",", "")) for r in v["rows"] for p in r["persons"])
        self.assertAlmostEqual(tot, 12000.0, places=2)
    def test_group_amount_equals_sum_of_persons(self):
        for r in self.view()["rows"]:
            self.assertAlmostEqual(float(r["amount"].replace(",", "")), sum(float(p["amount"].replace(",", "")) for p in r["persons"]), places=2)
    def test_blocked_persons_are_listed_with_zero(self):
        v = build_result(st({"SON": 1, "FULL_BRO": 3}), "so")
        bro = [r for r in v["rows"] if r["code"] == "FULL_BRO"][0]
        self.assertEqual(len(bro["persons"]), 3); self.assertTrue(all(p["fraction"] == "0" for p in bro["persons"]))
    def test_cents_never_lost_with_thirds(self):
        v = build_result(st({"DAUGHTER": 3}, gross=100), "en")
        self.assertEqual(sum(float(p["amount"].replace(",", "")) for p in v["rows"][0]["persons"]), 100.0)
    def test_derivation_is_generated_from_the_case(self):
        d = self.view()["derivation"]
        self.assertEqual(len(d), 5)
        self.assertIn("240", d[2]["body"])           # base 24 x10 for 2 wives and 5 sons
        self.assertIn("240 = 240", d[-1]["body"])
    def test_derivation_changes_with_case(self):
        a = build_result(st({"SON": 1, "DAUGHTER": 1}), "en")["derivation"]
        b = build_result(st({"SON": 5, "DAUGHTER": 5}), "en")["derivation"]
        self.assertNotEqual(a[-1]["body"], b[-1]["body"])
    def test_no_derivation_when_review(self):
        self.assertEqual(build_result(st({"DAUGHTER": 1}, agnates=None), "en")["derivation"], [])
    def test_report_lists_each_person(self):
        s = st(self.CASE); r = text_report(s, build_result(s, "so"), "so")
        self.assertIn("Wiil 5: 13/120", r); self.assertIn("Xaas 2: 1/16", r)

if __name__ == "__main__":
    unittest.main()
