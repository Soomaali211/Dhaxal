"""Shafi'i inheritance engine (v1). Exact arithmetic only (fractions.Fraction).

Sources encoded (see README, section "Sources"): Minhaj al-Talibin with Tuhfat al-Muhtaj
(as condensed in Mukhtasar Tuhfat al-Muhtaj, vol. 3 pp. 20-30), plus secondary sources for
Mushtarakah and Radd. Anything not encoded returns a REVIEW status; the engine never guesses.
"""
from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Dict, List, Optional

HEIR_CODES = [
    "HUSBAND", "WIFE", "FATHER", "TRUE_GF", "MOTHER", "MAT_GM", "PAT_GM",
    "SON", "DAUGHTER", "SONS_SON", "SONS_DAU",
    "FULL_BRO", "FULL_SIS", "CONS_BRO", "CONS_SIS", "MAT_SIB",
]
MAX_COUNT = {"HUSBAND": 1, "WIFE": 4, "FATHER": 1, "TRUE_GF": 1, "MOTHER": 1, "MAT_GM": 1, "PAT_GM": 1}

SIXTH, HALF, THIRD, QUARTER, EIGHTH, TWO_THIRDS = F(1, 6), F(1, 2), F(1, 3), F(1, 4), F(1, 8), F(2, 3)


@dataclass
class HeirResult:
    code: str
    count: int
    status: str            # FARD BINAFS BIGHAYR MAAGHAYR MUSHTARAKAH MUQASAMA AKDARIYYA NONE
    fraction: F            # total for the whole group (e.g. all sons together)
    blocked: bool
    reason: str            # machine key, translated by the presenter
    fixed: F = F(0)

    @property
    def per_person(self) -> F:
        return self.fraction / self.count if self.count else F(0)


@dataclass
class Result:
    status: str                      # NORMAL AWL RADD MUSHTARAKAH AKDARIYYA GRANDFATHER... INPUT ERROR REVIEW ...
    heirs: List[HeirResult]
    errors: List[str] = field(default_factory=list)
    flags: List[str] = field(default_factory=list)
    total: F = F(0)

    @property
    def ok(self) -> bool:
        return self.status in ("NORMAL", "AWL", "RADD", "MUSHTARAKAH", "AKDARIYYA",
                               "GRANDFATHER WITH SIBLINGS", "AWL (GRANDFATHER)") and self.total == 1

    @property
    def needs_review(self) -> bool:
        return self.status.startswith("REVIEW") or self.status == "INPUT ERROR"


def _validate(n: Dict[str, int], gender: str) -> List[str]:
    errs = []
    for c, v in n.items():
        if v < 0 or int(v) != v:
            errs.append(f"NEGATIVE_OR_FRACTION:{c}")
        if c in MAX_COUNT and v > MAX_COUNT[c]:
            errs.append(f"TOO_MANY:{c}")
    if gender not in ("M", "F"):
        errs.append("INVALID_GENDER")
    if gender == "M" and n["HUSBAND"] > 0:
        errs.append("HUSBAND_OF_MALE")
    if gender == "F" and n["WIFE"] > 0:
        errs.append("WIFE_OF_FEMALE")
    return errs


def calculate(counts: Dict[str, int], deceased_gender: str,
              treasury_orderly: Optional[bool] = None,
              other_agnates: Optional[bool] = None) -> Result:
    """deceased_gender: 'M' or 'F'.
    treasury_orderly: True/False/None (None = not answered).
    other_agnates: True = uncles/nephews/cousins/patron exist, False = none, None = not answered."""
    n = {}
    input_errs = []
    for c in HEIR_CODES:
        value = counts.get(c, 0)
        try:
            number = F(str(value))
            if number < 0 or number.denominator != 1:
                input_errs.append(f"NEGATIVE_OR_FRACTION:{c}")
                n[c] = 0
            else:
                n[c] = int(number)
        except (ValueError, TypeError, ZeroDivisionError):
            input_errs.append(f"INVALID_COUNT:{c}")
            n[c] = 0

    errs = input_errs + _validate(n, deceased_gender)
    if errs:
        hs = [HeirResult(c, n[c], "NONE", F(0), False, "INPUT_ERROR") for c in HEIR_CODES]
        return Result("INPUT ERROR", hs, errors=errs)

    HB, WF, FA, TG, MO, MG, PG = (n[k] for k in ("HUSBAND", "WIFE", "FATHER", "TRUE_GF", "MOTHER", "MAT_GM", "PAT_GM"))
    SO, DA, SS, SD = n["SON"], n["DAUGHTER"], n["SONS_SON"], n["SONS_DAU"]
    FB, FS, CB, CS, MS = n["FULL_BRO"], n["FULL_SIS"], n["CONS_BRO"], n["CONS_SIS"], n["MAT_SIB"]

    has_desc = SO + DA + SS + SD > 0
    sib_count = FB + FS + CB + CS + MS
    base_block = SO > 0 or SS > 0 or FA > 0 or TG > 0

    # ---- Hajb (blocking) ----
    blk = {c: False for c in HEIR_CODES}
    blk["TRUE_GF"] = FA > 0
    blk["MAT_GM"] = MO > 0
    blk["PAT_GM"] = MO > 0 or FA > 0
    blk["SONS_SON"] = SO > 0
    blk["SONS_DAU"] = SO > 0 or (DA >= 2 and SS == 0)
    blk["FULL_BRO"] = base_block
    blk["FULL_SIS"] = base_block
    blk["CONS_BRO"] = base_block or FB > 0
    blk["CONS_SIS"] = base_block or FB > 0 or (FS >= 2 and CB == 0) or (FS >= 1 and (DA > 0 or SD > 0))
    blk["MAT_SIB"] = has_desc or FA > 0 or TG > 0
    reason = {c: "" for c in HEIR_CODES}
    reason["TRUE_GF"] = "BY_FATHER"
    reason["MAT_GM"] = "BY_MOTHER"
    reason["PAT_GM"] = "BY_MOTHER_OR_FATHER"
    reason["SONS_SON"] = "BY_SON"
    reason["SONS_DAU"] = "BY_SON_OR_TWO_DAUGHTERS"
    for c in ("FULL_BRO", "FULL_SIS"):
        reason[c] = "BY_SON_FATHER_OR_GRANDFATHER"
    reason["CONS_BRO"] = reason["CONS_SIS"] = "BY_DESCENDANT_FATHER_OR_FULL_SIBLINGS"
    reason["MAT_SIB"] = "BY_DESCENDANT_FATHER_OR_GRANDFATHER"

    # ---- Fixed shares (fard) ----
    gharrawayn = (not has_desc) and sib_count < 2 and FA > 0 and (HB > 0 or WF > 0)
    spouse_nodesc = HALF if HB > 0 else (QUARTER if WF > 0 else F(0))
    mother_sixth = has_desc or sib_count >= 2
    gm_unblocked = (1 if MG > 0 and not blk["MAT_GM"] else 0) + (1 if PG > 0 and not blk["PAT_GM"] else 0)
    fs_maaghayr = (not blk["FULL_SIS"]) and FB == 0 and (DA > 0 or SD > 0)
    cs_maaghayr = (not blk["CONS_SIS"]) and CB == 0 and (DA > 0 or SD > 0) and FS == 0

    fx = {c: F(0) for c in HEIR_CODES}
    if HB: fx["HUSBAND"] = QUARTER if has_desc else HALF
    if WF: fx["WIFE"] = EIGHTH if has_desc else QUARTER
    if FA and has_desc: fx["FATHER"] = SIXTH
    if TG > 0 and not blk["TRUE_GF"] and has_desc: fx["TRUE_GF"] = SIXTH
    if MO:
        fx["MOTHER"] = (1 - spouse_nodesc) / 3 if gharrawayn else (SIXTH if mother_sixth else THIRD)
    if MG > 0 and not blk["MAT_GM"] and gm_unblocked: fx["MAT_GM"] = SIXTH / gm_unblocked
    if PG > 0 and not blk["PAT_GM"] and gm_unblocked: fx["PAT_GM"] = SIXTH / gm_unblocked
    if DA > 0 and SO == 0: fx["DAUGHTER"] = HALF if DA == 1 else TWO_THIRDS
    if SD > 0 and SO == 0 and not blk["SONS_DAU"] and SS == 0:
        if DA == 0: fx["SONS_DAU"] = HALF if SD == 1 else TWO_THIRDS
        elif DA == 1: fx["SONS_DAU"] = SIXTH
    if FS > 0 and not blk["FULL_SIS"] and FB == 0 and not fs_maaghayr:
        fx["FULL_SIS"] = HALF if FS == 1 else TWO_THIRDS
    if CS > 0 and not blk["CONS_SIS"] and CB == 0 and not cs_maaghayr:
        fx["CONS_SIS"] = SIXTH if FS == 1 else (HALF if CS == 1 else TWO_THIRDS)
    if MS > 0 and not blk["MAT_SIB"]: fx["MAT_SIB"] = SIXTH if MS == 1 else THIRD

    # ---- Asabah tiers ----
    no_t1_t4 = SO == 0 and SS == 0 and FA == 0 and TG == 0
    T1 = SO > 0
    T2 = SO == 0 and SS > 0
    T3 = SO == 0 and SS == 0 and FA > 0
    T4 = SO == 0 and SS == 0 and FA == 0 and TG > 0
    T5A = no_t1_t4 and FB > 0
    T5B = no_t1_t4 and FB == 0 and FS > 0 and (DA > 0 or SD > 0)
    T6A = no_t1_t4 and not T5A and not T5B and CB > 0
    T6B = no_t1_t4 and not T5A and not T5B and CB == 0 and CS > 0 and (DA > 0 or SD > 0) and FS == 0
    any_asabah = T1 or T2 or T3 or T4 or T5A or T5B or T6A or T6B

    fixed_sum = sum(fx.values(), F(0))
    residue = 1 - fixed_sum
    awl = residue < 0
    ab = {c: F(0) for c in HEIR_CODES}
    if residue > 0:   # (when awl, asabah receive nothing)
        if T3: ab["FATHER"] = residue
        if T4: ab["TRUE_GF"] = residue
        if T1:
            ab["SON"] = residue * 2 * SO / (2 * SO + DA)
            ab["DAUGHTER"] = residue * DA / (2 * SO + DA)
        if T2:
            ab["SONS_SON"] = residue * 2 * SS / (2 * SS + SD)
            ab["SONS_DAU"] = residue * SD / (2 * SS + SD)
        if T5A:
            ab["FULL_BRO"] = residue * 2 * FB / (2 * FB + FS)
            ab["FULL_SIS"] = residue * FS / (2 * FB + FS)
        elif T5B:
            ab["FULL_SIS"] = residue
        if T6A:
            ab["CONS_BRO"] = residue * 2 * CB / (2 * CB + CS)
            ab["CONS_SIS"] = residue * CS / (2 * CB + CS)
        elif T6B:
            ab["CONS_SIS"] = residue

    unclaimed = residue if (residue > 0 and not any_asabah) else F(0)
    radd_elig = fixed_sum - fx["HUSBAND"] - fx["WIFE"]
    radd = unclaimed > 0 and radd_elig > 0 and treasury_orderly is False
    bayt_almal = unclaimed > 0 and (radd_elig == 0 or treasury_orderly is True)
    treasury_unset = unclaimed > 0 and radd_elig > 0 and treasury_orderly is None

    final = {}
    status_code = {}
    for c in HEIR_CODES:
        spouse = c in ("HUSBAND", "WIFE")
        if awl:
            final[c] = fx[c] / fixed_sum
        else:
            final[c] = fx[c] + ab[c] + (unclaimed * fx[c] / radd_elig if (radd and not spouse) else 0)
        status_code[c] = "FARD" if fx[c] > 0 else "NONE"
    for c, t in (("FATHER", T3), ("TRUE_GF", T4), ("SON", T1), ("SONS_SON", T2), ("FULL_BRO", T5A), ("CONS_BRO", T6A)):
        if t and not awl: status_code[c] = "BINAFS"
    for c, t in (("DAUGHTER", T1), ("SONS_DAU", T2), ("FULL_SIS", T5A), ("CONS_SIS", T6A)):
        if t and not awl: status_code[c] = "BIGHAYR"
    if T5B and not awl: status_code["FULL_SIS"] = "MAAGHAYR"
    if T6B and not awl: status_code["CONS_SIS"] = "MAAGHAYR"

    case_status = "NORMAL"
    flags: List[str] = []

    # ---- Mushtarakah (Shafi'i/Maliki apply tashrik) ----
    mush = (HB > 0 and (MO > 0 or (MG > 0 and not blk["MAT_GM"]) or (PG > 0 and not blk["PAT_GM"]))
            and MS >= 2 and FB >= 1 and FA == 0 and TG == 0 and not has_desc and WF == 0 and fixed_sum == 1)
    # ---- Grandfather with siblings (Minhaj, Tuhfa vol.3 pp.28-30) ----
    gfs = TG > 0 and FA == 0 and SO == 0 and SS == 0 and (FB + FS + CB + CS) > 0
    akd = (HB > 0 and MO > 0 and TG > 0 and FA == 0 and FS + CS == 1 and FB + CB == 0
           and DA + SD + SO + SS == 0 and WF == 0)

    if mush:
        heads = MS + FB + FS
        pool = THIRD
        final["FULL_BRO"], final["FULL_SIS"], final["MAT_SIB"] = pool * FB / heads, pool * FS / heads, pool * MS / heads
        for c in ("FULL_BRO", "FULL_SIS", "MAT_SIB"): status_code[c] = "MUSHTARAKAH"
        case_status = "MUSHTARAKAH"
    elif gfs:
        fxo = fx["HUSBAND"] + fx["WIFE"] + fx["MOTHER"] + fx["MAT_GM"] + fx["PAT_GM"] + fx["DAUGHTER"] + fx["SONS_DAU"]
        R = 1 - fxo
        case_b = R < SIXTH
        U = 2 * (FB + CB) + (FS + CS)
        gf = max(R * 2 / (2 + U), R / 3, SIXTH)
        R2 = max(F(0), R - gf)
        den = fxo + SIXTH if case_b else F(1)
        daus = DA > 0 or SD > 0
        for c in ("HUSBAND", "WIFE", "MOTHER", "MAT_GM", "PAT_GM", "DAUGHTER", "SONS_DAU"):
            final[c] = fx[c] / den
        final["TRUE_GF"] = SIXTH / den if case_b else gf
        fb = fs = cb = cs = F(0)
        if akd:
            final["HUSBAND"], final["MOTHER"], final["TRUE_GF"] = F(9, 27), F(6, 27), F(8, 27)
            fs = F(4, 27) if FS == 1 else F(0)
            cs = F(4, 27) if CS == 1 else F(0)
            case_status = "AKDARIYYA"
        elif not case_b:
            fu = 2 * FB + FS
            if FB > 0:
                fb, fs, fs_take = R2 * 2 * FB / fu, R2 * FS / fu, None
                left = F(0)
            else:
                fs_take = F(0) if FS == 0 else (R2 if daus else min(R2, F(2, 3) if FS >= 2 else HALF))
                fs = fs_take
                left = F(0) if (FS > 0 and daus) else R2 - fs_take
            if left > 0:
                if CB > 0:
                    cb, cs = left * 2 * CB / (2 * CB + CS), left * CS / (2 * CB + CS)
                elif CS > 0:
                    cs = left if (daus and FS == 0) else min(left, F(2, 3) if CS >= 2 else HALF)
        if case_b:
            case_status = "AWL (GRANDFATHER)"
        elif not akd:
            case_status = "GRANDFATHER WITH SIBLINGS"
        final["FULL_BRO"], final["FULL_SIS"], final["CONS_BRO"], final["CONS_SIS"] = fb, fs, cb, cs
        for c in ("TRUE_GF", "FULL_BRO", "FULL_SIS", "CONS_BRO", "CONS_SIS"):
            status_code[c] = "AKDARIYYA" if akd else "MUQASAMA"
        blk_override = {c: final[c] == 0 for c in ("FULL_BRO", "FULL_SIS", "CONS_BRO", "CONS_SIS")}
        for c, v in blk_override.items():
            blk[c] = v
            reason[c] = "NOTHING_LEFT_AFTER_GRANDFATHER"
        blk["MAT_SIB"] = True
        reason["MAT_SIB"] = "BY_DESCENDANT_FATHER_OR_GRANDFATHER"
    else:
        if awl: case_status = "AWL"
        elif bayt_almal: case_status = "REVIEW REQUIRED - BAYT AL-MAL"
        elif radd: case_status = "RADD"
        if treasury_unset: case_status = "REVIEW REQUIRED - SET BAYT AL-MAL STATUS"
        if unclaimed > 0 and other_agnates is not False:
            case_status = "REVIEW REQUIRED - OTHER AGNATES"

    if (gfs or mush) and unclaimed > 0:
        case_status = "REVIEW REQUIRED - OTHER AGNATES"

    total = sum(final.values(), F(0))
    if case_status in ("NORMAL", "AWL", "RADD", "MUSHTARAKAH", "AKDARIYYA", "GRANDFATHER WITH SIBLINGS",
                       "AWL (GRANDFATHER)") and total != 1:
        case_status = "REVIEW REQUIRED - TOTAL DOES NOT RECONCILE"
    if sum(n.values()) == 0:
        case_status = "REVIEW REQUIRED - NO HEIRS ENTERED"

    heirs = []
    for c in HEIR_CODES:
        is_blk = blk[c] and n[c] > 0 and final[c] == 0
        heirs.append(HeirResult(c, n[c], status_code[c] if final[c] > 0 else "NONE", final[c],
                                is_blk, reason[c] if is_blk else "", fx[c]))
    return Result(case_status, heirs, errors=[], flags=flags, total=total)
