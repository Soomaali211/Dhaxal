"""Pure view-model layer: turns engine results into display rows. No UI imports; fully testable."""
from decimal import Decimal
from fractions import Fraction as F
from typing import Dict, List, Optional

from engine import HEIR_CODES, calculate, net_estate, allocate_cents
from i18n import HEIRS, STATUS, STAT, WHY, BLOCK, tr, t

REVIEW_MSG_KEYS = ("review_msg",)


def frac_text(f: F) -> str:
    return "0" if f == 0 else (str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}")


def pct_text(f: F) -> str:
    return f"{float(f * 100):.2f}%"


def money(d: Decimal) -> str:
    return f"{d:,.2f}"


def visible_fields(state: Dict) -> List[str]:
    """Which count fields to show. A field with an entered value is never hidden."""
    n = lambda c: int(state["counts"].get(c, 0))
    g = state["gender"]
    show = ["HUSBAND" if g == "F" else "WIFE", "FATHER", "MOTHER", "SON", "DAUGHTER"]
    desc = n("SON") + n("DAUGHTER") + n("SONS_SON") + n("SONS_DAU") > 0
    cand = {
        "TRUE_GF": n("FATHER") == 0,
        "MAT_GM": n("MOTHER") == 0,
        "PAT_GM": n("MOTHER") == 0 and n("FATHER") == 0,
        "SONS_SON": n("SON") == 0,
        "SONS_DAU": n("SON") == 0,
        "FULL_BRO": n("SON") + n("SONS_SON") + n("FATHER") == 0,
        "FULL_SIS": n("SON") + n("SONS_SON") + n("FATHER") == 0,
        "CONS_BRO": n("SON") + n("SONS_SON") + n("FATHER") == 0,
        "CONS_SIS": n("SON") + n("SONS_SON") + n("FATHER") == 0,
        "MAT_SIB": (not desc) and n("FATHER") == 0 and n("TRUE_GF") == 0,
    }
    for c, ok in cand.items():
        if ok or n(c) > 0:
            show.append(c)
    return show


def build_result(state: Dict, lang: str) -> Dict:
    counts = {c: int(state["counts"].get(c, 0)) for c in HEIR_CODES}
    net, warn = net_estate(state.get("gross", 0) or 0, state.get("funeral", 0) or 0,
                           state.get("debts", 0) or 0, state.get("bequest", 0) or 0)
    res = calculate(counts, state["gender"], state.get("treasury"), state.get("agnates"))
    entered = [h for h in res.heirs if h.count > 0]
    amounts = allocate_cents(net, {h.code: h.fraction for h in entered}) if res.total == 1 else \
        {h.code: Decimal(int(net * h.fraction * 100)) / 100 for h in entered}
    rows = []
    for h in entered:  # every entered heir is listed, including those who receive nothing
        if h.blocked:
            why = tr(BLOCK, h.reason, lang) if h.reason in BLOCK else t("review_msg", lang)
        else:
            why = tr(WHY, h.status, lang).format(frac=frac_text(h.fraction))
        rows.append({
            "code": h.code, "name": tr(HEIRS, h.code, lang), "count": h.count,
            "status": tr(STAT, h.status, lang), "blocked": h.blocked,
            "fraction": frac_text(h.fraction), "percent": pct_text(h.fraction),
            "per_person": frac_text(h.per_person) if h.count > 1 else "",
            "amount": money(amounts[h.code]), "why": why,
        })
    if res.status in STATUS:
        status_text, level = tr(STATUS, res.status, lang), "ok"
    elif res.status == "INPUT ERROR":
        status_text, level = t("err_msg", lang), "error"
    else:
        status_text, level = t("review_msg", lang), "review"
    warnings = []
    if warn["BEQUEST_OVER_THIRD"]: warnings.append(t("w_bequest", lang))
    if warn["DEBTS_EXCEED_ESTATE"]: warnings.append(t("w_debts", lang))
    return {
        "status_code": res.status, "status_text": status_text, "level": level,
        "rows": rows, "net": money(Decimal(net.numerator) / Decimal(net.denominator)),
        "total": frac_text(res.total), "warnings": warnings, "ok": res.ok,
        "madhhab": "shafii",
    }


def text_report(state: Dict, view: Dict, lang: str) -> str:
    lines = [t("app", lang) + " - " + t("sub", lang), f"{t('net', lang)}: {view['net']}", view["status_text"], ""]
    for r in view["rows"]:
        lines.append(f"{r['name']} x{r['count']}: {r['fraction']} ({r['percent']}) = {r['amount']}  [{r['status']}]")
        lines.append(f"   {r['why']}")
    lines += ["", f"{t('total', lang)}: {view['total']}", t("ref", lang), t("disclaimer", lang)]
    return "\n".join(lines)
