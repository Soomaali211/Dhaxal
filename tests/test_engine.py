import os, sys, unittest
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from engine import calculate, net_estate, allocate_cents

def run(counts, gender="M", treasury=False, agnates=False):
    r = calculate(counts, gender, treasury, agnates)
    return r, {h.code: h.fraction for h in r.heirs if h.count}

class Shafii(unittest.TestCase):
    def check(self, counts, expect, gender="M", treasury=False, agnates=False, status=None):
        r, got = run(counts, gender, treasury, agnates)
        for k, v in expect.items():
            self.assertEqual(got[k], F(v), f"{k}: {got[k]} != {v} ({r.status})")
        self.assertEqual(r.total, 1, r.status)
        if status: self.assertEqual(r.status, status)

    # ---- basics / hajb / awl / radd (Minhaj fara'id chapters) ----
    def test_husband_daughter_radd(self): self.check({"HUSBAND":1,"DAUGHTER":1},{"HUSBAND":F(1,4),"DAUGHTER":F(3,4)},"F",status="RADD")
    def test_two_daughters_radd(self): self.check({"DAUGHTER":2},{"DAUGHTER":1},status="RADD")
    def test_awl_sisters(self): self.check({"HUSBAND":1,"FULL_SIS":2,"MOTHER":1},{"HUSBAND":F(3,8),"FULL_SIS":F(1,2),"MOTHER":F(1,8)},"F",status="AWL")
    def test_awl_with_father(self): self.check({"WIFE":1,"FATHER":1,"MOTHER":1,"DAUGHTER":2},{"WIFE":F(3,27),"FATHER":F(4,27),"MOTHER":F(4,27),"DAUGHTER":F(16,27)},status="AWL")
    def test_sons_daughters(self): self.check({"SON":2,"DAUGHTER":1},{"SON":F(4,5),"DAUGHTER":F(1,5)})
    def test_many_children(self): self.check({"SON":5,"DAUGHTER":7},{"SON":F(10,17),"DAUGHTER":F(7,17)})
    def test_father_asabah_with_daughter(self): self.check({"FATHER":1,"MOTHER":1,"DAUGHTER":1},{"FATHER":F(1,3),"MOTHER":F(1,6),"DAUGHTER":F(1,2)})
    def test_sister_maaghayr(self): self.check({"FULL_SIS":1,"DAUGHTER":1},{"DAUGHTER":F(1,2),"FULL_SIS":F(1,2)})
    def test_brother_sister(self): self.check({"FULL_BRO":1,"FULL_SIS":1},{"FULL_BRO":F(2,3),"FULL_SIS":F(1,3)})
    def test_mother_two_brothers(self): self.check({"MOTHER":1,"FULL_BRO":2},{"MOTHER":F(1,6),"FULL_BRO":F(5,6)})
    def test_son_daughter_tier(self): self.check({"WIFE":1,"SONS_DAU":1,"SONS_SON":1},{"WIFE":F(1,8),"SONS_SON":F(7,12),"SONS_DAU":F(7,24)})
    def test_two_full_sisters_block_cons_sister(self):
        r, g = run({"FULL_SIS":2,"CONS_SIS":1}); self.assertEqual(g["CONS_SIS"], 0); self.assertTrue([h for h in r.heirs if h.code=="CONS_SIS"][0].blocked)
    def test_one_full_sister_cons_sister_sixth(self): self.check({"FULL_SIS":1,"CONS_SIS":1},{"FULL_SIS":F(3,4),"CONS_SIS":F(1,4)},status="RADD")

    # ---- Gharrawayn, grandfather rules (Tuhfa vol.3 p.23) ----
    def test_gharrawayn_wife(self): self.check({"WIFE":1,"FATHER":1,"MOTHER":1},{"WIFE":F(1,4),"MOTHER":F(1,4),"FATHER":F(1,2)})
    def test_gharrawayn_husband(self): self.check({"HUSBAND":1,"FATHER":1,"MOTHER":1},{"HUSBAND":F(1,2),"MOTHER":F(1,6),"FATHER":F(1,3)},"F")
    def test_mother_with_grandfather_keeps_third(self): self.check({"WIFE":1,"MOTHER":1,"TRUE_GF":1},{"WIFE":F(1,4),"MOTHER":F(1,3),"TRUE_GF":F(5,12)})
    def test_father_blocks_grandfather_and_brothers(self): self.check({"FATHER":1,"MOTHER":1,"TRUE_GF":1,"FULL_BRO":1},{"FATHER":F(2,3),"MOTHER":F(1,3),"TRUE_GF":0,"FULL_BRO":0})

    # ---- Mushtarakah ----
    def test_mushtarakah(self): self.check({"HUSBAND":1,"MOTHER":1,"MAT_SIB":2,"FULL_BRO":1},{"HUSBAND":F(1,2),"MOTHER":F(1,6),"MAT_SIB":F(2,9),"FULL_BRO":F(1,9)},"F",status="MUSHTARAKAH")
    def test_mushtarakah_with_sisters(self): self.check({"HUSBAND":1,"MOTHER":1,"MAT_SIB":2,"FULL_BRO":1,"FULL_SIS":2},{"MAT_SIB":F(2,15),"FULL_BRO":F(1,15),"FULL_SIS":F(2,15)},"F",status="MUSHTARAKAH")
    def test_no_mushtarakah_with_only_full_sister_awl(self): self.check({"HUSBAND":1,"MOTHER":1,"MAT_SIB":2,"FULL_SIS":1},{"HUSBAND":F(1,3),"MOTHER":F(1,9),"MAT_SIB":F(2,9),"FULL_SIS":F(1,3)},"F",status="AWL")

    # ---- Grandfather with siblings: examples from Minhaj/Tuhfa (vol.3 pp.28-30) ----
    def test_gf_3_brothers(self): self.check({"TRUE_GF":1,"FULL_BRO":3},{"TRUE_GF":F(1,3),"FULL_BRO":F(2,3)},status="GRANDFATHER WITH SIBLINGS")
    def test_gf_1_brother(self): self.check({"TRUE_GF":1,"FULL_BRO":1},{"TRUE_GF":F(1,2),"FULL_BRO":F(1,2)})
    def test_gf_2_brothers(self): self.check({"TRUE_GF":1,"FULL_BRO":2},{"TRUE_GF":F(1,3),"FULL_BRO":F(2,3)})
    def test_gf_1_sister(self): self.check({"TRUE_GF":1,"FULL_SIS":1},{"TRUE_GF":F(2,3),"FULL_SIS":F(1,3)})
    def test_wife_gf_3_brothers(self): self.check({"WIFE":1,"TRUE_GF":1,"FULL_BRO":3},{"WIFE":F(1,4),"TRUE_GF":F(1,4),"FULL_BRO":F(1,2)})
    def test_mother_gf_sister(self): self.check({"MOTHER":1,"TRUE_GF":1,"FULL_SIS":1},{"MOTHER":F(1,3),"TRUE_GF":F(4,9),"FULL_SIS":F(2,9)})
    def test_2d_gf_brother_sixth(self): self.check({"DAUGHTER":2,"TRUE_GF":1,"FULL_BRO":1},{"DAUGHTER":F(2,3),"TRUE_GF":F(1,6),"FULL_BRO":F(1,6)})
    def test_gf_fb_cb_muadda(self): self.check({"TRUE_GF":1,"FULL_BRO":1,"CONS_BRO":1},{"TRUE_GF":F(1,3),"FULL_BRO":F(2,3),"CONS_BRO":0})
    def test_gf_fs_cb_asl10(self): self.check({"TRUE_GF":1,"FULL_SIS":1,"CONS_BRO":1},{"TRUE_GF":F(4,10),"FULL_SIS":F(5,10),"CONS_BRO":F(1,10)})
    def test_gf_2fs_cb(self): self.check({"TRUE_GF":1,"FULL_SIS":2,"CONS_BRO":1},{"TRUE_GF":F(1,3),"FULL_SIS":F(2,3),"CONS_BRO":0})
    def test_gf_2fs_cs_asl5(self): self.check({"TRUE_GF":1,"FULL_SIS":2,"CONS_SIS":1},{"TRUE_GF":F(2,5),"FULL_SIS":F(3,5),"CONS_SIS":0})
    def test_wife_mother_gf_fs_cb(self): self.check({"WIFE":1,"MOTHER":1,"TRUE_GF":1,"FULL_SIS":1,"CONS_BRO":1},{"WIFE":F(1,4),"MOTHER":F(1,6),"TRUE_GF":F(7,30),"FULL_SIS":F(7,20),"CONS_BRO":0})
    def test_daughter_gf_fs_cb(self): self.check({"DAUGHTER":1,"TRUE_GF":1,"FULL_SIS":1,"CONS_BRO":1},{"DAUGHTER":F(1,2),"TRUE_GF":F(1,5),"FULL_SIS":F(3,10),"CONS_BRO":0})
    def test_awl_15(self): self.check({"DAUGHTER":2,"MOTHER":1,"HUSBAND":1,"TRUE_GF":1,"FULL_BRO":1},{"DAUGHTER":F(8,15),"MOTHER":F(2,15),"HUSBAND":F(3,15),"TRUE_GF":F(2,15),"FULL_BRO":0},"F",status="AWL (GRANDFATHER)")
    def test_sixth_left_brother_drops(self): self.check({"DAUGHTER":2,"MOTHER":1,"TRUE_GF":1,"FULL_BRO":1},{"DAUGHTER":F(2,3),"MOTHER":F(1,6),"TRUE_GF":F(1,6),"FULL_BRO":0})
    def test_akdariyya(self): self.check({"HUSBAND":1,"MOTHER":1,"TRUE_GF":1,"FULL_SIS":1},{"HUSBAND":F(9,27),"MOTHER":F(6,27),"TRUE_GF":F(8,27),"FULL_SIS":F(4,27)},"F",status="AKDARIYYA")
    def test_akdariyya_cons_sister(self): self.check({"HUSBAND":1,"MOTHER":1,"TRUE_GF":1,"CONS_SIS":1},{"CONS_SIS":F(4,27)},"F",status="AKDARIYYA")
    def test_two_sisters_take_sixth(self): self.check({"HUSBAND":1,"MOTHER":1,"TRUE_GF":1,"FULL_SIS":1,"CONS_SIS":1},{"HUSBAND":F(1,2),"MOTHER":F(1,6),"TRUE_GF":F(1,6),"FULL_SIS":F(1,6),"CONS_SIS":0},"F")

    # ---- never silent ----
    def test_agnates_unanswered_review(self):
        r = calculate({"DAUGHTER":1},"M",False,None); self.assertTrue(r.status.startswith("REVIEW"))
    def test_agnates_yes_review(self):
        r = calculate({"DAUGHTER":1},"M",False,True); self.assertTrue(r.status.startswith("REVIEW"))
    def test_treasury_unanswered_review(self):
        r = calculate({"HUSBAND":1,"DAUGHTER":1},"F",None,False); self.assertTrue(r.status.startswith("REVIEW"))
    def test_treasury_orderly_no_radd(self):
        r = calculate({"HUSBAND":1,"DAUGHTER":1},"F",True,False); self.assertTrue(r.status.startswith("REVIEW")); self.assertEqual(r.total, F(3,4))
    def test_husband_of_male_error(self):
        self.assertEqual(calculate({"HUSBAND":1,"SON":1},"M",False,False).status, "INPUT ERROR")
    def test_five_wives_error(self):
        self.assertEqual(calculate({"WIFE":5},"M",False,False).status, "INPUT ERROR")
    def test_no_heirs_review(self):
        self.assertTrue(calculate({},"M",False,False).status.startswith("REVIEW"))

    def test_fractional_heir_count_rejected(self):
        self.assertEqual(calculate({"SON": 1.5}, "M").status, "INPUT ERROR")

    def test_negative_heir_count_rejected(self):
        self.assertEqual(calculate({"SON": -1}, "M").status, "INPUT ERROR")

    def test_invalid_deceased_gender_rejected(self):
        self.assertEqual(calculate({"SON": 1}, "X").status, "INPUT ERROR")

class Estate(unittest.TestCase):
    def test_order_and_cap(self):
        net, w = net_estate(10000, 500, 1500, 5000)   # after = 8000, cap 8000/3
        self.assertEqual(net, F(16000, 3)); self.assertTrue(w["BEQUEST_OVER_THIRD"])
    def test_allocation_sums_exactly(self):
        fr = {"a": F(1, 3), "b": F(1, 3), "c": F(1, 3)}
        out = allocate_cents(F(100), fr); self.assertEqual(sum(out.values()), 100)
    def test_debts_exceed(self):
        net, w = net_estate(1000, 0, 2000, 0); self.assertEqual(net, 0); self.assertTrue(w["DEBTS_EXCEED_ESTATE"])

    def test_negative_estate_inputs_stop_calculation(self):
        for values in [
            (-100, 0, 0, 0),
            (1000, -100, 0, 0),
            (1000, 0, -100, 0),
            (1000, 0, 0, -100),
        ]:
            with self.subTest(values=values):
                net, warnings = net_estate(*values)
                self.assertEqual(net, 0)
                self.assertTrue(warnings["NEGATIVE_INPUT"])

if __name__ == "__main__":
    unittest.main()
