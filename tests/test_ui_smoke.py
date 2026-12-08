"""Control-flow smoke test with a fake `flet` module. It proves the app logic runs end to end;
it does NOT validate the real Flet API or the visual result (run the app on a device for that)."""
import os, sys, unittest
from unittest.mock import MagicMock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.modules["flet"] = MagicMock()
import main as app_main  # noqa: E402

class Smoke(unittest.TestCase):
    def make(self):
        page = MagicMock(); page.client_storage.get.return_value = "[]"
        return app_main.App(page, splash_seconds=0), page
    def test_full_flow_all_languages(self):
        for lang in ("so", "ar", "en"):
            a, page = self.make(); a.set_lang(lang)
            a.set_gender("F"); a.set_count("HUSBAND", 1); a.set_count("DAUGHTER", 1)
            a.set_field("gross", "10000"); a.set_tri("agnates", {"no"}); a.set_tri("treasury", {"no"})
            for step in (2, 3): a.go(step)
            self.assertGreater(page.update.call_count, 5)
    def test_counts_clamped_and_gender_clears_spouse(self):
        a, _ = self.make()
        a.set_count("HUSBAND", 5); self.assertEqual(a.s["counts"]["HUSBAND"], 1)
        a.set_count("SON", 40); self.assertEqual(a.s["counts"]["SON"], 40)   # no cap on children
        a.set_count("WIFE", 9); self.assertEqual(a.s["counts"]["WIFE"], 4)
        a.set_gender("M"); self.assertEqual(a.s["counts"]["HUSBAND"], 0)
    def test_new_case_keeps_language(self):
        a, _ = self.make(); a.set_lang("ar"); a.set_count("SON", 2); a.new_case()
        self.assertEqual(a.s["lang"], "ar"); self.assertEqual(a.s["counts"], {})
    def test_result_screen_with_many_persons(self):
        a, page = self.make(); a.set_count("WIFE", 2); a.set_count("FATHER", 1); a.set_count("MOTHER", 1); a.set_count("SON", 5)
        a.set_field("gross", "12000"); a.set_tri("agnates", {"no"}); a.go(3)
        self.assertGreater(page.update.call_count, 3)
    def test_splash_then_setup_and_tabs(self):
        page = MagicMock(); page.client_storage.get.return_value = "[]"
        a = app_main.App(page, splash_seconds=0); self.assertEqual(a.s["step"], app_main.SETUP)
        a.nav_changed(1); self.assertEqual(a.s["tab"], "saved"); a.nav_changed(0); self.assertEqual(a.s["tab"], "calc")
    def test_other_schools_do_not_switch(self):
        a, _ = self.make(); a.pick_school("hanafi", False); self.assertEqual(a.s["madhhab"], "shafii")
    def test_save_and_reopen_case(self):
        import json
        store = {}
        page = MagicMock(); page.client_storage.get.side_effect = lambda k: store.get(k); page.client_storage.set.side_effect = lambda k, v: store.__setitem__(k, v)
        a = app_main.App(page, splash_seconds=0); a.set_field("name", "Axmed"); a.set_count("WIFE", 2); a.set_count("SON", 5); a.set_tri("agnates", {"no"}); a.set_field("gross", "12000"); a.go(3)
        from presenter import build_result
        a.save_case(build_result(a.s, "so")); cases = json.loads(store["cases"]); self.assertEqual(cases[0]["name"], "Axmed")
        a.new_case(); a.open_case(cases[0]); self.assertEqual(a.s["counts"]["SON"], 5); self.assertEqual(str(a.s["gross"]), "12000")
    def test_money_parsing(self):
        self.assertEqual(str(app_main.num("1,250.50")), "1250.50"); self.assertEqual(str(app_main.num("abc")), "0")

if __name__ == "__main__":
    unittest.main()
