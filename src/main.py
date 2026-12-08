"""Xisaabiyaha Dhaxalka - Flet (Material 3) front end. All fiqh logic lives in engine/, never here."""
import json
import threading
import time
from decimal import Decimal, InvalidOperation

import flet as ft

from engine import net_estate
from engine.rules import MAX_COUNT
from i18n import LANGS, RTL, HEIRS, D, t, tr
from presenter import build_result, visible_fields, text_report

GREEN, GREEN_DARK, GREEN_TINT = "#1B7F4B", "#0F5A34", "#E6F3EB"
INK, MUTED, LINE, WHITE = "#16241C", "#5B6B61", "#D5E3DA", "#FFFFFF"
AMBER_BG, AMBER_FG, RED_BG, RED_FG = "#FFF4DB", "#7A5200", "#FDE7E4", "#9B1C14"

SPLASH, SETUP, HEIRS_STEP, RESULT = 0, 1, 2, 3
IMMEDIATE = ["HUSBAND", "WIFE", "FATHER", "MOTHER", "SON", "DAUGHTER"]
SCHOOLS = [("shafii", "Shaafici", True), ("hanafi", "Xanafi", False), ("maliki", "Maaliki", False), ("hanbali", "Xanbali", False)]
LANG_NAMES = {"so": "Soomaali", "ar": "العربية", "en": "English"}


def num(s) -> Decimal:
    try:
        return Decimal(str(s).replace(",", "").strip() or "0")
    except InvalidOperation:
        return Decimal(0)


def new_state(lang="so") -> dict:
    return {"step": SETUP, "tab": "calc", "lang": lang, "madhhab": "shafii", "gender": "M", "counts": {},
            "name": "", "date": "", "case_id": None, "others_open": False,
            "gross": Decimal(0), "funeral": Decimal(0), "debts": Decimal(0), "bequest": Decimal(0),
            "treasury": None, "agnates": None}


class App:
    def __init__(self, page: "ft.Page", splash_seconds: float = 1.6):
        self.page = page
        self.s = new_state()
        self.s["step"] = SPLASH
        page.title = "Xisaabiyaha Dhaxalka"
        page.theme_mode = ft.ThemeMode.LIGHT
        page.theme = ft.Theme(color_scheme_seed=GREEN, use_material3=True, font_family="Inter")
        page.fonts = {"Inter": "fonts/Inter-Regular.otf", "Inter Medium": "fonts/Inter-Medium.otf",
                      "Inter SemiBold": "fonts/Inter-SemiBold.otf"}
        page.bgcolor = WHITE
        page.padding = 0
        self.render()
        if splash_seconds > 0:
            threading.Thread(target=self._leave_splash, args=(splash_seconds,), daemon=True).start()
        else:
            self.go(SETUP)

    def _leave_splash(self, secs):
        time.sleep(secs)
        if self.s["step"] == SPLASH:
            self.go(SETUP)

    # ---------- helpers ----------
    @property
    def lang(self):
        return self.s["lang"]

    def T(self, key):
        return t(key, self.lang)

    def txt(self, value, size=15, color=INK, weight="Inter", **kw):
        return ft.Text(value, size=size, color=color, font_family=weight, **kw)

    def go(self, step):
        self.s["step"], self.s["tab"] = step, "calc"
        self.render()

    def set_lang(self, lang):
        self.s["lang"] = lang
        self.render()

    def set_count(self, code, value):
        self.s["counts"][code] = max(0, min(MAX_COUNT.get(code, 9999), int(value)))
        self.render()

    def set_field(self, key, value):
        self.s[key] = num(value) if key in ("gross", "funeral", "debts", "bequest") else value

    def set_tri(self, key, selected):
        sel = next(iter(selected), None)
        self.s[key] = {"yes": True, "no": False}.get(sel)
        self.render()

    def set_gender(self, g):
        self.s["gender"] = g
        self.s["counts"]["HUSBAND" if g == "M" else "WIFE"] = 0   # an impossible spouse is never kept
        self.render()

    def pick_school(self, key, ready):
        if ready:
            self.s["madhhab"] = key
            self.render()
        else:
            self.page.open(ft.SnackBar(ft.Text(self.T("school_soon"))))

    def snack(self, msg):
        try:
            self.page.open(ft.SnackBar(ft.Text(msg)))
        except Exception:
            pass

    # ---------- components ----------
    def school_bar(self):
        btns = []
        for key, label, ready in SCHOOLS:
            sel = self.s["madhhab"] == key
            cls = ft.FilledButton if sel else ft.OutlinedButton
            btns.append(cls(label, on_click=lambda e, k=key, r=ready: self.pick_school(k, r)))
        return ft.Row(btns, scroll=ft.ScrollMode.AUTO, spacing=8)

    def count_row(self, code):
        v = int(self.s["counts"].get(code, 0))
        parse = lambda e, c=code: self.set_count(c, int(e.control.value) if str(e.control.value).isdigit() else 0)
        field = ft.TextField(value=str(v), width=72, height=44, text_align=ft.TextAlign.CENTER,
                             keyboard_type=ft.KeyboardType.NUMBER, border_color=LINE, content_padding=8,
                             on_blur=parse, on_submit=parse)
        return ft.Container(padding=ft.padding.symmetric(vertical=6), content=ft.Row([
            ft.Container(self.txt(tr(HEIRS, code, self.lang), 15), expand=True),
            ft.IconButton(ft.Icons.REMOVE, icon_color=GREEN_DARK, on_click=lambda e, c=code: self.set_count(c, v - 1)),
            field,
            ft.IconButton(ft.Icons.ADD, icon_color=GREEN_DARK, on_click=lambda e, c=code: self.set_count(c, v + 1)),
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER))

    def field(self, key, label, keyboard=None, hint=None):
        v = self.s[key]
        shown = v if isinstance(v, str) else ("" if v == 0 else str(v))
        return ft.TextField(label=label, value=shown, hint_text=hint, keyboard_type=keyboard or ft.KeyboardType.TEXT,
                            border_color=LINE, focused_border_color=GREEN, border_radius=12,
                            on_change=lambda e, k=key: self.set_field(k, e.control.value))

    def tri(self, key, question, note):
        cur = self.s[key]
        sel = {"yes"} if cur is True else ({"no"} if cur is False else set())
        return ft.Column([
            self.txt(question, 15, weight="Inter Medium"), self.txt(note, 12, MUTED),
            ft.SegmentedButton(selected=sel, allow_empty_selection=True, allow_multiple_selection=False,
                               segments=[ft.Segment(value="yes", label=ft.Text(self.T("yes"))),
                                         ft.Segment(value="no", label=ft.Text(self.T("no")))],
                               on_change=lambda e, k=key: self.set_tri(k, e.control.selected))], spacing=6)

    def section(self, controls):
        return ft.Container(padding=ft.padding.symmetric(horizontal=20, vertical=8), content=ft.Column(controls, spacing=12))

    # ---------- screens ----------
    def splash(self):
        return ft.Container(expand=True, alignment=ft.alignment.center, on_click=lambda e: self.go(SETUP), content=ft.Column([
            ft.Container(width=112, height=112, border_radius=32, bgcolor=GREEN, alignment=ft.alignment.center,
                         content=self.txt("1/2", 40, WHITE, "Inter SemiBold")),
            self.txt(self.T("app"), 26, GREEN_DARK, "Inter SemiBold", text_align=ft.TextAlign.CENTER),
            self.txt(self.T("all_schools"), 13, MUTED, text_align=ft.TextAlign.CENTER),
            ft.ProgressRing(width=22, height=22, stroke_width=3, color=GREEN),
            self.txt(self.T("splash_note"), 11, MUTED, text_align=ft.TextAlign.CENTER),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, spacing=18))

    def step_setup(self):
        net, warn = net_estate(self.s["gross"], self.s["funeral"], self.s["debts"], self.s["bequest"])
        warns = ([self.txt(self.T("w_bequest"), 12, AMBER_FG)] if warn["BEQUEST_OVER_THIRD"] else []) + \
                ([self.txt(self.T("w_debts"), 12, AMBER_FG)] if warn["DEBTS_EXCEED_ESTATE"] else [])
        if warn["NEGATIVE_INPUT"]:
            warns.insert(0, self.txt(self.T("w_negative_input"), 12, AMBER_FG))
        K = ft.KeyboardType.NUMBER
        return [
            self.section([self.txt(self.T("deceased"), 13, MUTED), self.field("name", self.T("name")),
                          self.txt(self.T("gender"), 13, MUTED),
                          ft.SegmentedButton(selected={self.s["gender"]}, segments=[
                              ft.Segment(value="M", label=ft.Text(self.T("male"))), ft.Segment(value="F", label=ft.Text(self.T("female")))],
                              on_change=lambda e: self.set_gender(next(iter(e.control.selected)))),
                          ft.Container(padding=12, border_radius=12, bgcolor=GREEN_TINT, content=self.txt(self.T("gender_note"), 12, GREEN_DARK)),
                          self.field("date", self.T("date"), hint="YYYY-MM-DD")]),
            self.section([self.txt(self.T("estate"), 13, MUTED),
                          self.field("gross", self.T("gross"), K), self.field("funeral", self.T("funeral"), K),
                          self.field("debts", self.T("debts"), K), self.field("bequest", self.T("bequest"), K),
                          ft.Container(padding=14, border_radius=16, bgcolor=GREEN_TINT, content=ft.Column([
                              self.txt(self.T("net"), 12, MUTED), self.txt(f"{float(net):,.2f}", 24, GREEN_DARK, "Inter SemiBold")])),
                          *warns]),
        ]

    def step_heirs(self):
        vis = visible_fields(self.s)
        main = [c for c in vis if c in IMMEDIATE]
        other = [c for c in vis if c not in IMMEDIATE]
        opened = self.s["others_open"] or any(self.s["counts"].get(c, 0) > 0 for c in other)
        tile = ft.Container(border_radius=16, border=ft.border.all(1, LINE), content=ft.ExpansionTile(
            title=self.txt(self.T("others"), 15, weight="Inter Medium"), subtitle=self.txt(self.T("others_sub"), 12, MUTED),
            initially_expanded=opened, on_change=lambda e: self.s.update(others_open=(str(e.data).lower() == "true")),
            controls=[ft.Container(padding=ft.padding.symmetric(horizontal=16), content=ft.Column([self.count_row(c) for c in other]))]))
        return [self.section([self.txt(self.T("limits"), 12, MUTED), *[self.count_row(c) for c in main],
                              *([tile] if other else []), ft.Divider(color=LINE), self.txt(self.T("important"), 13, MUTED),
                              self.tri("agnates", self.T("agnates_q"), self.T("agnates_note")),
                              self.tri("treasury", self.T("treasury_q"), self.T("treasury_note"))])]

    def person_rows(self, r):
        """Every individual heir with the exact share he or she received (also for blocked heirs)."""
        if r["count"] < 2:
            return []
        rows = [ft.Divider(height=1, color=LINE), self.txt(tr(D, "each", self.lang), 12, MUTED)]
        for p in r["persons"]:
            rows.append(ft.Row([ft.Container(self.txt(p["label"], 13), expand=True), self.txt(p["fraction"], 13, MUTED),
                                self.txt(p["percent"], 12, MUTED), self.txt(p["amount"], 14, INK, "Inter Medium")], spacing=10))
        return rows

    def derivation_panel(self, v):
        if not v["derivation"]:
            return []
        steps = [ft.ExpansionTile(title=self.txt(f"{i}. {s['title']}", 14, GREEN_DARK, "Inter Medium"),
                                  controls=[ft.Container(self.txt(s["body"], 13, INK), padding=ft.padding.only(left=16, right=16, bottom=12))],
                                  initially_expanded=False) for i, s in enumerate(v["derivation"], 1)]
        return [ft.Container(border_radius=16, border=ft.border.all(1, LINE), content=ft.ExpansionTile(
            title=self.txt(tr(D, "title", self.lang), 15, GREEN_DARK, "Inter SemiBold"),
            subtitle=self.txt(tr(D, "hint", self.lang), 12, MUTED), controls=steps, initially_expanded=False))]

    def step_result(self):
        v = build_result(self.s, self.lang)
        bg, fg = {"ok": (GREEN_TINT, GREEN_DARK), "review": (AMBER_BG, AMBER_FG), "error": (RED_BG, RED_FG)}[v["level"]]
        cards = []
        for r in v["rows"]:
            cards.append(ft.Container(padding=14, border_radius=16, border=ft.border.all(1, LINE), content=ft.Column([
                ft.Row([ft.Column([self.txt(f"{r['name']} x{r['count']}", 15, weight="Inter SemiBold"), self.txt(r["status"], 12, MUTED)], spacing=2, expand=True),
                        ft.Column([self.txt(r["fraction"], 20, MUTED if r["blocked"] else GREEN_DARK, "Inter SemiBold"), self.txt(r["percent"], 12, MUTED)],
                                  horizontal_alignment=ft.CrossAxisAlignment.END, spacing=2)]),
                ft.Row([self.txt(self.T("amount"), 12, MUTED), self.txt(r["amount"], 14, INK, "Inter Medium")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                self.txt(r["why"], 13, MUTED), *self.person_rows(r)], spacing=6)))
        title = self.s["name"] or ""
        return [self.section([
            *([self.txt(title, 16, weight="Inter SemiBold")] if title else []),
            ft.Container(padding=14, border_radius=16, bgcolor=bg, content=self.txt(v["status_text"], 15, fg, "Inter SemiBold")),
            ft.Row([self.txt(self.T("net"), 13, MUTED), self.txt(v["net"], 18, GREEN_DARK, "Inter SemiBold")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            *[self.txt(w, 12, AMBER_FG) for w in v["warnings"]], *cards, *self.derivation_panel(v),
            ft.Row([self.txt(self.T("total"), 13, MUTED), self.txt(v["total"], 14)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            self.txt(self.T("ref"), 11, MUTED), self.txt(self.T("disclaimer"), 11, MUTED),
            ft.Row([ft.FilledButton(self.T("save"), on_click=lambda e: self.save_case(v)),
                    ft.OutlinedButton(self.T("share"), on_click=lambda e: self.copy_report(v))], wrap=True)])]

    # ---------- saved cases ----------
    def load_cases(self):
        try:
            return json.loads(self.page.client_storage.get("cases") or "[]")
        except Exception:
            return []

    def save_case(self, view):
        try:
            cases = self.load_cases()
            cid = self.s["case_id"] or int(time.time() * 1000)
            self.s["case_id"] = cid
            snap = {k: (str(v) if isinstance(v, Decimal) else v) for k, v in self.s.items() if k not in ("step", "tab")}
            entry = {"id": cid, "ts": int(time.time()), "name": self.s["name"] or f"{self.T('case')} {len(cases) + 1}",
                     "madhhab": self.s["madhhab"], "status": view["status_text"], "net": view["net"], "state": snap}
            cases = [entry] + [c for c in cases if c["id"] != cid]
            self.page.client_storage.set("cases", json.dumps(cases[:100]))
            self.snack(self.T("saved_ok"))
        except Exception:
            pass   # saving is a convenience; never block the calculation

    def open_case(self, c):
        st = dict(c["state"])
        for k in ("gross", "funeral", "debts", "bequest"):
            st[k] = Decimal(st[k])
        self.s.update(st)
        self.s["step"], self.s["tab"] = RESULT, "calc"
        self.render()

    def delete_case(self, cid):
        try:
            self.page.client_storage.set("cases", json.dumps([c for c in self.load_cases() if c["id"] != cid]))
        except Exception:
            pass
        self.render()

    def saved_view(self):
        q = (self.s.get("query") or "").lower()
        cases = [c for c in self.load_cases() if q in c["name"].lower()]
        body = [ft.TextField(hint_text=self.T("search"), prefix_icon=ft.Icons.SEARCH, border_color=LINE, border_radius=12,
                             value=self.s.get("query", ""), on_submit=lambda e: (self.s.update(query=e.control.value), self.render()))]
        if not cases:
            body.append(self.txt(self.T("no_saved"), 14, MUTED))
        for c in cases:
            body.append(ft.Container(padding=14, border_radius=16, border=ft.border.all(1, LINE), on_click=lambda e, c=c: self.open_case(c),
                content=ft.Row([ft.Column([self.txt(c["name"], 15, weight="Inter SemiBold"),
                                           self.txt(time.strftime("%Y-%m-%d", time.localtime(c["ts"])) + "  " + c["status"], 12, MUTED),
                                           self.txt(f"{self.T('net')}: {c['net']}", 13, GREEN_DARK)], spacing=3, expand=True),
                                ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_color=MUTED, tooltip=self.T("delete"),
                                              on_click=lambda e, i=c["id"]: self.delete_case(i))])))
        body.append(ft.FilledButton(self.T("new"), on_click=lambda e: self.new_case()))
        return [self.section(body)]

    # ---------- actions ----------
    def copy_report(self, view):
        self.page.set_clipboard(text_report(self.s, view, self.lang))

    def new_case(self):
        self.s = new_state(self.s["lang"])
        self.render()

    def nav_changed(self, idx):
        self.s["tab"] = "calc" if idx == 0 else "saved"
        self.render()

    # ---------- shell ----------
    def render(self):
        p, s = self.page, self.s
        try:
            p.rtl = RTL[s["lang"]]
        except Exception:
            pass
        p.controls.clear()
        if s["step"] == SPLASH:
            p.add(ft.SafeArea(self.splash(), expand=True))
            p.update()
            return
        in_saved = s["tab"] == "saved"
        names = {SETUP: "step1", HEIRS_STEP: "step2", RESULT: "step3"}
        body = self.saved_view() if in_saved else {SETUP: self.step_setup, HEIRS_STEP: self.step_heirs, RESULT: self.step_result}[s["step"]]()
        menu = ft.PopupMenuButton(icon=ft.Icons.TRANSLATE, items=[ft.PopupMenuItem(text=LANG_NAMES[l], on_click=lambda e, l=l: self.set_lang(l)) for l in LANGS])
        head = [ft.Row([ft.Column([self.txt(self.T("app"), 20, GREEN_DARK, "Inter SemiBold"), self.txt(self.T("sub"), 12, MUTED)], spacing=2, expand=True), menu])]
        if not in_saved:
            head += [self.school_bar(), ft.ProgressBar(value=s["step"] / 3, color=GREEN, bgcolor=GREEN_TINT),
                     self.txt(f"{s['step']}/3  {self.T(names[s['step']])}", 14, MUTED)]
        header = ft.Container(padding=ft.padding.only(left=20, right=20, top=16, bottom=8), content=ft.Column(head, spacing=8))
        nav = []
        if not in_saved:
            if s["step"] > SETUP:
                nav.append(ft.OutlinedButton(self.T("back"), on_click=lambda e: self.go(s["step"] - 1)))
            if s["step"] < RESULT:
                nav.append(ft.FilledButton(self.T("calc") if s["step"] == HEIRS_STEP else self.T("next"), on_click=lambda e: self.go(s["step"] + 1)))
            else:
                nav.append(ft.FilledButton(self.T("new"), on_click=lambda e: self.new_case()))
        footer = ft.Container(padding=ft.padding.symmetric(horizontal=20, vertical=10), border=ft.border.only(top=ft.BorderSide(1, LINE)),
                              content=ft.Row(nav, alignment=ft.MainAxisAlignment.END, spacing=12)) if nav else ft.Container()
        bar = ft.NavigationBar(selected_index=1 if in_saved else 0, on_change=lambda e: self.nav_changed(int(e.control.selected_index)),
                               destinations=[ft.NavigationBarDestination(icon=ft.Icons.CALCULATE_OUTLINED, label=self.T("tab_calc")),
                                             ft.NavigationBarDestination(icon=ft.Icons.BOOKMARK_BORDER, label=self.T("tab_saved"))])
        p.add(ft.SafeArea(ft.Column([header, ft.Container(ft.Column(body, scroll=ft.ScrollMode.AUTO), expand=True), footer, bar], expand=True, spacing=0), expand=True))
        p.update()


def main(page: "ft.Page"):
    App(page)


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")
