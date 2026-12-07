"""Xisaabiyaha Dhaxalka - Flet (Material 3) front end. All fiqh logic lives in engine/, never here."""
import json
import time
from decimal import Decimal, InvalidOperation

import flet as ft

from engine import net_estate
from engine.rules import MAX_COUNT
from i18n import LANGS, RTL, t, tr, STATUS
from presenter import build_result, visible_fields, text_report
from i18n import HEIRS, D

GREEN, GREEN_DARK, GREEN_TINT = "#1B7F4B", "#0F5A34", "#E6F3EB"
INK, MUTED, LINE, WHITE = "#16241C", "#5B6B61", "#D5E3DA", "#FFFFFF"
AMBER_BG, AMBER_FG, RED_BG, RED_FG = "#FFF4DB", "#7A5200", "#FDE7E4", "#9B1C14"

STEP1, STEP2, STEP3, STEP4 = 1, 2, 3, 4
IMMEDIATE = ["HUSBAND", "WIFE", "FATHER", "MOTHER", "SON", "DAUGHTER"]
SCHOOLS = [("shafii", "الشافعي", "Shafi'i", True), ("hanafi", "الحنفي", "Hanafi", False),
           ("maliki", "المالكي", "Maliki", False), ("hanbali", "الحنبلي", "Hanbali", False)]


def num(s) -> Decimal:
    try:
        return Decimal(str(s).replace(",", "").strip() or "0")
    except InvalidOperation:
        return Decimal(0)


def new_state() -> dict:
    return {"step": STEP1, "lang": "so", "madhhab": "shafii", "gender": "M", "counts": {},
            "gross": Decimal(0), "funeral": Decimal(0), "debts": Decimal(0), "bequest": Decimal(0),
            "treasury": None, "agnates": None}


class App:
    def __init__(self, page: "ft.Page"):
        self.page = page
        self.s = new_state()
        page.title = "Xisaabiyaha Dhaxalka"
        page.theme_mode = ft.ThemeMode.LIGHT
        page.theme = ft.Theme(color_scheme_seed=GREEN, use_material3=True, font_family="Inter")
        page.fonts = {"Inter": "fonts/Inter-Regular.otf", "Inter Medium": "fonts/Inter-Medium.otf",
                      "Inter SemiBold": "fonts/Inter-SemiBold.otf"}
        page.bgcolor = WHITE
        page.padding = 0
        self.render()

    # ---------- small helpers ----------
    @property
    def lang(self):
        return self.s["lang"]

    def T(self, key):
        return t(key, self.lang)

    def txt(self, value, size=15, color=INK, weight="Inter", **kw):
        return ft.Text(value, size=size, color=color, font_family=weight, **kw)

    def go(self, step):
        self.s["step"] = step
        self.render()

    def set_lang(self, lang):
        self.s["lang"] = lang
        self.render()

    def set_count(self, code, value):
        mx = MAX_COUNT.get(code, 9999)
        self.s["counts"][code] = max(0, min(mx, int(value)))
        self.render()

    def set_money(self, key, value):
        self.s[key] = num(value)

    def set_tri(self, key, selected):
        sel = next(iter(selected), None)
        self.s[key] = {"yes": True, "no": False}.get(sel)
        self.render()

    # ---------- components ----------
    def count_row(self, code):
        v = int(self.s["counts"].get(code, 0))
        field = ft.TextField(value=str(v), width=72, height=44, text_align=ft.TextAlign.CENTER,
                             keyboard_type=ft.KeyboardType.NUMBER, border_color=LINE, content_padding=8,
                             on_blur=lambda e, c=code: self.set_count(c, int(e.control.value or 0) if str(e.control.value).isdigit() else 0),
                             on_submit=lambda e, c=code: self.set_count(c, int(e.control.value or 0) if str(e.control.value).isdigit() else 0))
        return ft.Container(
            padding=ft.padding.symmetric(vertical=6),
            content=ft.Row([
                ft.Container(self.txt(tr(HEIRS, code, self.lang), 15), expand=True),
                ft.IconButton(ft.Icons.REMOVE, icon_color=GREEN_DARK, on_click=lambda e, c=code: self.set_count(c, v - 1)),
                field,
                ft.IconButton(ft.Icons.ADD, icon_color=GREEN_DARK, on_click=lambda e, c=code: self.set_count(c, v + 1)),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER))

    def money_field(self, key, label):
        v = self.s[key]
        return ft.TextField(label=label, value=("" if v == 0 else str(v)), keyboard_type=ft.KeyboardType.NUMBER,
                            border_color=LINE, focused_border_color=GREEN, border_radius=12,
                            on_change=lambda e, k=key: self.set_money(k, e.control.value))

    def tri(self, key, question, note):
        cur = self.s[key]
        sel = {"yes"} if cur is True else ({"no"} if cur is False else set())
        return ft.Column([
            self.txt(question, 15, weight="Inter Medium"),
            self.txt(note, 12, MUTED),
            ft.SegmentedButton(selected=sel, allow_empty_selection=True, allow_multiple_selection=False,
                               segments=[ft.Segment(value="yes", label=ft.Text(self.T("yes"))),
                                         ft.Segment(value="no", label=ft.Text(self.T("no")))],
                               on_change=lambda e, k=key: self.set_tri(k, e.control.selected)),
        ], spacing=6)

    def section(self, controls):
        return ft.Container(padding=ft.padding.symmetric(horizontal=20, vertical=8), content=ft.Column(controls, spacing=12))

    # ---------- steps ----------
    def step1(self):
        cards = []
        for key, ar, en, ready in SCHOOLS:
            selected = ready and self.s["madhhab"] == key
            cards.append(ft.Container(
                padding=14, border_radius=16, bgcolor=GREEN_TINT if selected else WHITE,
                border=ft.border.all(1.5 if selected else 1, GREEN if selected else LINE),
                opacity=1 if ready else 0.5,
                content=ft.Row([ft.Column([self.txt(ar, 18, weight="Inter SemiBold"), self.txt(en, 13, MUTED)], spacing=2, expand=True),
                                ft.Icon(ft.Icons.CHECK_CIRCLE, color=GREEN) if selected else
                                self.txt("" if ready else self.T("coming"), 12, MUTED)])))
        net, warn = net_estate(self.s["gross"], self.s["funeral"], self.s["debts"], self.s["bequest"])
        warns = ([self.txt(self.T("w_bequest"), 12, AMBER_FG)] if warn["BEQUEST_OVER_THIRD"] else []) + \
                ([self.txt(self.T("w_debts"), 12, AMBER_FG)] if warn["DEBTS_EXCEED_ESTATE"] else [])
        return [
            self.section([self.txt(self.T("madhhab"), 13, MUTED), *cards, self.txt(self.T("madhhab_note"), 12, MUTED)]),
            self.section([
                self.txt(self.T("gender"), 13, MUTED),
                ft.SegmentedButton(selected={self.s["gender"]}, segments=[
                    ft.Segment(value="M", label=ft.Text(self.T("male"))), ft.Segment(value="F", label=ft.Text(self.T("female")))],
                    on_change=lambda e: self.set_gender(next(iter(e.control.selected)))),
                self.money_field("gross", self.T("gross")), self.money_field("funeral", self.T("funeral")),
                self.money_field("debts", self.T("debts")), self.money_field("bequest", self.T("bequest")),
                ft.Container(padding=14, border_radius=16, bgcolor=GREEN_TINT, content=ft.Column([
                    self.txt(self.T("net"), 12, MUTED),
                    self.txt(f"{float(net):,.2f}", 24, GREEN_DARK, "Inter SemiBold")])),
                *warns]),
        ]

    def set_gender(self, g):
        self.s["gender"] = g
        self.s["counts"]["HUSBAND" if g == "M" else "WIFE"] = 0   # impossible spouse is never kept
        self.render()

    def step2(self):
        vis = [c for c in visible_fields(self.s) if c in IMMEDIATE]
        return [self.section([self.txt(self.T("limits"), 12, MUTED), *[self.count_row(c) for c in vis]])]

    def step3(self):
        vis = [c for c in visible_fields(self.s) if c not in IMMEDIATE]
        return [self.section([*[self.count_row(c) for c in vis],
                              ft.Divider(color=LINE),
                              self.tri("agnates", self.T("agnates_q"), self.T("agnates_note")),
                              self.tri("treasury", self.T("treasury_q"), self.T("treasury_note"))])]

    def step4(self):
        v = build_result(self.s, self.lang)
        bg, fg = {"ok": (GREEN_TINT, GREEN_DARK), "review": (AMBER_BG, AMBER_FG), "error": (RED_BG, RED_FG)}[v["level"]]
        cards = []
        for r in v["rows"]:
            cards.append(ft.Container(padding=14, border_radius=16, border=ft.border.all(1, LINE), content=ft.Column([
                ft.Row([ft.Column([self.txt(f"{r['name']} x{r['count']}", 15, weight="Inter SemiBold"),
                                   self.txt(r["status"], 12, MUTED)], spacing=2, expand=True),
                        ft.Column([self.txt(r["fraction"], 20, MUTED if r["blocked"] else GREEN_DARK, "Inter SemiBold"),
                                   self.txt(r["percent"], 12, MUTED)], horizontal_alignment=ft.CrossAxisAlignment.END, spacing=2)]),
                ft.Row([self.txt(self.T("amount"), 12, MUTED), self.txt(r["amount"], 14, INK, "Inter Medium")],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                *([ft.Row([self.txt(self.T("perperson"), 12, MUTED), self.txt(r["per_person"], 13)],
                          alignment=ft.MainAxisAlignment.SPACE_BETWEEN)] if r["per_person"] else []),
                self.txt(r["why"], 13, MUTED),
                *self.person_rows(r)], spacing=6)))
        return [self.section([
            ft.Container(padding=14, border_radius=16, bgcolor=bg,
                         content=self.txt(v["status_text"], 15, fg, "Inter SemiBold")),
            ft.Row([self.txt(self.T("net"), 13, MUTED), self.txt(v["net"], 18, GREEN_DARK, "Inter SemiBold")],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            *[self.txt(w, 12, AMBER_FG) for w in v["warnings"]], *cards, *self.derivation_panel(v),
            ft.Row([self.txt(self.T("total"), 13, MUTED), self.txt(v["total"], 14)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            self.txt(self.T("ref"), 11, MUTED), self.txt(self.T("disclaimer"), 11, MUTED),
            ft.Row([ft.OutlinedButton(self.T("share"), on_click=lambda e: self.copy_report(v)),
                    ft.OutlinedButton(self.T("history"), on_click=lambda e: self.show_history())], wrap=True),
        ])]

    def person_rows(self, r):
        """Every individual heir with the exact share he or she received (also shown for blocked heirs)."""
        if r["count"] < 2:
            return []
        rows = [ft.Divider(height=1, color=LINE), self.txt(tr(D, "each", self.lang), 12, MUTED)]
        for p in r["persons"]:
            rows.append(ft.Row([ft.Container(self.txt(p["label"], 13), expand=True),
                                self.txt(p["fraction"], 13, MUTED), self.txt(p["percent"], 12, MUTED),
                                self.txt(p["amount"], 14, INK, "Inter Medium")], spacing=10))
        return rows

    def derivation_panel(self, v):
        """Expandable, case-specific explanation: tap the panel, then any step."""
        if not v["derivation"]:
            return []
        steps = [ft.ExpansionTile(title=self.txt(f"{i}. {s['title']}", 14, GREEN_DARK, "Inter Medium"),
                                  controls=[ft.Container(self.txt(s["body"], 13, INK), padding=ft.padding.only(left=16, right=16, bottom=12))],
                                  initially_expanded=False, tile_padding=ft.padding.symmetric(horizontal=8))
                 for i, s in enumerate(v["derivation"], 1)]
        return [ft.Container(border_radius=16, border=ft.border.all(1, LINE), content=ft.ExpansionTile(
            title=self.txt(tr(D, "title", self.lang), 15, GREEN_DARK, "Inter SemiBold"),
            subtitle=self.txt(tr(D, "hint", self.lang), 12, MUTED), controls=steps, initially_expanded=False))]

    # ---------- actions ----------
    def copy_report(self, view):
        self.page.set_clipboard(text_report(self.s, view, self.lang))

    def save_history(self, view):
        try:
            hist = json.loads(self.page.client_storage.get("history") or "[]")
            snap = {k: (str(v) if isinstance(v, Decimal) else v) for k, v in self.s.items() if k != "step"}
            hist.insert(0, {"ts": int(time.time()), "madhhab": self.s["madhhab"], "status": view["status_code"],
                            "engine": "1.0", "state": snap})
            self.page.client_storage.set("history", json.dumps(hist[:25]))
        except Exception:
            pass   # history is a convenience; never block the calculation

    def show_history(self):
        try:
            hist = json.loads(self.page.client_storage.get("history") or "[]")
        except Exception:
            hist = []
        items = [ft.ListTile(title=ft.Text(time.strftime("%Y-%m-%d %H:%M", time.localtime(h["ts"]))),
                             subtitle=ft.Text(f"{h['madhhab']} - {h['status']}"),
                             on_click=lambda e, h=h: self.load(h)) for h in hist]
        self.dlg = ft.AlertDialog(title=ft.Text(self.T("history")), content=ft.Column(items, tight=True, scroll=ft.ScrollMode.AUTO))
        self.page.open(self.dlg)

    def load(self, h):
        st = h["state"]
        for k in ("gross", "funeral", "debts", "bequest"):
            st[k] = Decimal(st[k])
        self.s.update(st)
        self.s["step"] = STEP4
        self.page.close(self.dlg)
        self.render()

    def new_case(self):
        lang = self.s["lang"]
        self.s = new_state()
        self.s["lang"] = lang
        self.render()

    # ---------- shell ----------
    def render(self):
        p, s = self.page, self.s
        try:
            p.rtl = RTL[s["lang"]]
        except Exception:
            pass
        titles = {1: "step1", 2: "step2", 3: "step3", 4: "step4"}
        body = {1: self.step1, 2: self.step2, 3: self.step3, 4: self.step4}[s["step"]]()
        if s["step"] == STEP4:
            self.save_history_once()
        nav = []
        if s["step"] > STEP1:
            nav.append(ft.OutlinedButton(self.T("back"), on_click=lambda e: self.go(s["step"] - 1)))
        if s["step"] < STEP4:
            label = self.T("calc") if s["step"] == STEP3 else self.T("next")
            nav.append(ft.FilledButton(label, on_click=lambda e: self.go(s["step"] + 1)))
        else:
            nav.append(ft.FilledButton(self.T("new"), on_click=lambda e: self.new_case()))
        header = ft.Container(padding=ft.padding.only(left=20, right=20, top=20, bottom=8), content=ft.Column([
            ft.Row([ft.Column([self.txt(self.T("app"), 22, GREEN_DARK, "Inter SemiBold"), self.txt(self.T("sub"), 12, MUTED)],
                              spacing=2, expand=True),
                    ft.SegmentedButton(selected={s["lang"]}, show_selected_icon=False,
                                       segments=[ft.Segment(value=l, label=ft.Text(l.upper())) for l in LANGS],
                                       on_change=lambda e: self.set_lang(next(iter(e.control.selected))))]),
            ft.ProgressBar(value=s["step"] / 4, color=GREEN, bgcolor=GREEN_TINT),
            self.txt(f"{s['step']}/4  {self.T(titles[s['step']])}", 14, MUTED)], spacing=8))
        footer = ft.Container(padding=ft.padding.symmetric(horizontal=20, vertical=12), border=ft.border.only(top=ft.BorderSide(1, LINE)),
                              content=ft.Row(nav, alignment=ft.MainAxisAlignment.END, spacing=12))
        p.controls.clear()
        p.add(ft.SafeArea(ft.Column([header, ft.Container(ft.Column(body, scroll=ft.ScrollMode.AUTO), expand=True), footer], expand=True), expand=True))
        p.update()

    def save_history_once(self):
        sig = json.dumps({k: str(v) for k, v in self.s.items() if k != "step"}, sort_keys=True)
        if getattr(self, "_last_sig", None) != sig:
            self._last_sig = sig
            self.save_history(build_result(self.s, self.lang))


def main(page: "ft.Page"):
    App(page)


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")
