"""Pure view-model layer: turns engine results into display rows. No UI imports; fully testable."""
from decimal import Decimal
from fractions import Fraction as F
from functools import reduce
from math import lcm
from typing import Dict, List

from engine import HEIR_CODES, calculate, net_estate, allocate_cents
from i18n import HEIRS, STATUS, STAT, WHY, BLOCK, PERSON, D, tr, t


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
        "TRUE_GF": n("FATHER") == 0, "MAT_GM": n("MOTHER") == 0,
        "PAT_GM": n("MOTHER") == 0 and n("FATHER") == 0,
        "SONS_SON": n("SON") == 0, "SONS_DAU": n("SON") == 0,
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


def _derivation(entered, persons_frac, res, lang) -> List[Dict]:
    """Step-by-step explanation generated from the actual result (nothing is hard-coded per case)."""
    name = lambda h: tr(HEIRS, h.code, lang)
    steps = []
    fixed = [h for h in entered if h.status == "FARD" and h.fixed > 0]
    fixed_sum = sum((h.fixed for h in fixed), F(0))
    body = "\n".join(f"{name(h)}: {frac_text(h.fixed)}" for h in fixed) or tr(D, "none_fixed", lang)
    steps.append({"title": tr(D, "fixed", lang), "body": body})
    resid_heirs = [h for h in entered if h.status in ("BINAFS", "BIGHAYR", "MAAGHAYR") and h.fraction > 0]
    if resid_heirs:
        who = ", ".join(name(h) for h in resid_heirs)
        steps.append({"title": tr(D, "resid", lang),
                      "body": tr(D, "resid_body", lang).format(fixed=frac_text(fixed_sum), res=frac_text(1 - fixed_sum), who=who)})
    if res.status in STATUS and res.status != "NORMAL":
        steps.append({"title": tr(D, "special", lang), "body": tr(STATUS, res.status, lang)})
    group_den = reduce(lcm, [h.fraction.denominator for h in entered if h.fraction > 0], 1)
    base = reduce(lcm, [f.denominator for f in persons_frac.values() if f > 0], 1)
    k = base // group_den if base % group_den == 0 else base
    body = (tr(D, "base_k1", lang).format(asl=group_den) if k == 1 else
            tr(D, "base_k", lang).format(asl=group_den, k=k, n=base))
    steps.append({"title": tr(D, "base", lang), "body": body})
    lines, total_units = [], 0
    for h in entered:
        if h.fraction == 0:
            continue
        each = int(h.per_person * base)
        total_units += each * h.count
        lines.append(tr(D, "units_line", lang).format(name=name(h) + (f" x{h.count}" if h.count > 1 else ""),
                                                      u=each * h.count, n=base, each=each))
    steps.append({"title": tr(D, "units", lang), "body": "\n".join(lines)})
    steps.append({"title": tr(D, "check", lang), "body": tr(D, "check_body", lang).format(sum=total_units, n=base)})
    return steps


def build_result(state: Dict, lang: str) -> Dict:
    counts = {c: state["counts"].get(c, 0) for c in HEIR_CODES}
    net, warn = net_estate(state.get("gross", 0) or 0, state.get("funeral", 0) or 0,
                           state.get("debts", 0) or 0, state.get("bequest", 0) or 0)
    res = calculate(counts, state["gender"], state.get("treasury"), state.get("agnates"))
    input_error = warn["NEGATIVE_INPUT"] or res.status == "INPUT ERROR"
    entered = [h for h in res.heirs if h.count > 0] if not input_error else []

    # every individual person gets an exact share; amounts are allocated per person so everything adds up
    person_frac = {f"{h.code}#{i}": h.per_person for h in entered for i in range(1, h.count + 1)}
    if res.total == 1:
        amounts = allocate_cents(net, person_frac)
    else:
        amounts = {k: Decimal(int(net * v * 100)) / 100 for k, v in person_frac.items()}

    rows = []
    for h in entered:  # every entered heir is listed, including those who receive nothing
        persons = []
        for i in range(1, h.count + 1):
            label = tr(PERSON, h.code, lang) + (f" {i}" if h.count > 1 else "")
            pf = person_frac[f"{h.code}#{i}"]
            persons.append({"label": label, "fraction": frac_text(pf), "percent": pct_text(pf),
                            "amount": money(amounts[f"{h.code}#{i}"])})
        group_amount = sum((amounts[f"{h.code}#{i}"] for i in range(1, h.count + 1)), Decimal(0))
        if h.blocked:
            why = tr(BLOCK, h.reason, lang) if h.reason in BLOCK else t("review_msg", lang)
        else:
            why = tr(WHY, h.status, lang).format(frac=frac_text(h.fraction))
        rows.append({
            "code": h.code, "name": tr(HEIRS, h.code, lang), "count": h.count,
            "status": tr(STAT, h.status, lang), "blocked": h.blocked,
            "fraction": frac_text(h.fraction), "percent": pct_text(h.fraction),
            "per_person": frac_text(h.per_person) if h.count > 1 else "",
            "amount": money(group_amount), "why": why, "persons": persons,
        })
    if input_error:
        status_text, level = t("err_msg", lang), "error"
    elif res.status in STATUS:
        status_text, level = tr(STATUS, res.status, lang), "ok"
    else:
        status_text, level = t("review_msg", lang), "review"
    warnings = []
    if warn["NEGATIVE_INPUT"]: warnings.append(t("w_negative_input", lang))
    if warn["BEQUEST_OVER_THIRD"]: warnings.append(t("w_bequest", lang))
    if warn["DEBTS_EXCEED_ESTATE"]: warnings.append(t("w_debts", lang))
    derivation = _derivation(entered, person_frac, res, lang) if res.ok and not input_error else []
    return {
        "status_code": "INPUT ERROR" if input_error else res.status, "status_text": status_text, "level": level,
        "rows": rows, "net": money(Decimal(net.numerator) / Decimal(net.denominator)),
        "total": "—" if input_error else frac_text(res.total), "warnings": warnings, "ok": res.ok and not input_error,
        "madhhab": "shafii", "derivation": derivation,
    }


def text_report(state: Dict, view: Dict, lang: str) -> str:
    lines = [t("app", lang) + " - " + t("sub", lang), f"{t('net', lang)}: {view['net']}", view["status_text"], ""]
    for r in view["rows"]:
        lines.append(f"{r['name']} x{r['count']}: {r['fraction']} ({r['percent']}) = {r['amount']}  [{r['status']}]")
        lines.append(f"   {r['why']}")
        if r["count"] > 1:
            for p in r["persons"]:
                lines.append(f"   - {p['label']}: {p['fraction']} ({p['percent']}) = {p['amount']}")
    if view["derivation"]:
        lines += ["", tr(D, "title", lang)]
        for i, s in enumerate(view["derivation"], 1):
            lines.append(f"{i}. {s['title']}")
            lines += ["   " + ln for ln in s["body"].split("\n")]
    lines += ["", f"{t('total', lang)}: {view['total']}", t("ref", lang), t("disclaimer", lang)]
    return "\n".join(lines)
