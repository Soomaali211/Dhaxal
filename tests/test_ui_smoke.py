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
        return app_main.App(page), page
    def test_full_flow_all_languages(self):
        for lang in ("so", "ar", "en"):
            a, page = self.make(); a.set_lang(lang)
            a.set_gender("F"); a.set_count("HUSBAND", 1); a.set_count("DAUGHTER", 1)
            a.set_money("gross", "10000"); a.set_tri("agnates", {"no"}); a.set_tri("treasury", {"no"})
            for step in (2, 3, 4): a.go(step)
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
        a.set_money("gross", "12000"); a.set_tri("agnates", {"no"}); a.go(4)
        self.assertGreater(page.update.call_count, 3)
    def test_money_parsing(self):
        self.assertEqual(str(app_main.num("1,250.50")), "1250.50"); self.assertEqual(str(app_main.num("abc")), "0")

if __name__ == "__main__":
    unittest.main()
