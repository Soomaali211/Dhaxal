"""Estate deductions (funeral, then debts, then wasiyyah capped at 1/3) and exact money allocation."""
from decimal import Decimal
from fractions import Fraction as F
from typing import Dict, Tuple


def _f(x) -> F:
    return F(Decimal(str(x)))


def net_estate(gross, funeral=0, debts=0, bequest=0) -> Tuple[F, Dict[str, bool]]:
    """Returns (net distributable estate, warnings). Wasiyyah is capped at one third of what remains
    after funeral and debts; a larger bequest needs heirs' consent and is NOT applied here."""
    g, fu, de, be = _f(gross), _f(funeral), _f(debts), _f(bequest)
    warn = {"NEGATIVE_INPUT": min(g, fu, de, be) < 0, "BEQUEST_OVER_THIRD": False, "DEBTS_EXCEED_ESTATE": False}
    if warn["NEGATIVE_INPUT"]:
        return F(0), warn
    after = g - fu - de
    if after < 0:
        warn["DEBTS_EXCEED_ESTATE"] = True
        after = F(0)
    cap = after / 3
    if be > cap:
        warn["BEQUEST_OVER_THIRD"] = True
    return after - min(be, cap), warn


def allocate_cents(net: F, fractions: Dict[str, F]) -> Dict[str, Decimal]:
    """Largest-remainder allocation in cents so the amounts add up exactly to the net estate."""
    cents = net * 100
    total_cents = int(cents)  # whole cents available (remaining fraction of a cent is ignored)
    raw = {k: cents * v for k, v in fractions.items()}
    base = {k: int(v) for k, v in raw.items()}
    left = total_cents - sum(base.values())
    order = sorted(fractions, key=lambda k: raw[k] - base[k], reverse=True)
    for k in order[:max(left, 0)]:
        base[k] += 1
    return {k: Decimal(v) / 100 for k, v in base.items()}
