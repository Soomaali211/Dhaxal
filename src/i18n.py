"""Somali (primary), Arabic (RTL) and English strings. Review the Somali wording with a native speaker."""
LANGS = ["so", "ar", "en"]
RTL = {"so": False, "ar": True, "en": False}

HEIRS = {  # code: (so, ar, en)
    "HUSBAND": ("Ninka", "الزوج", "Husband"),
    "WIFE": ("Xaasaska", "الزوجات", "Wife / wives"),
    "FATHER": ("Aabbaha", "الأب", "Father"),
    "TRUE_GF": ("Awoowe (aabbaha aabbihiis)", "الجد (أبو الأب)", "Grandfather (father's father)"),
    "MOTHER": ("Hooyada", "الأم", "Mother"),
    "MAT_GM": ("Ayeeyo (hooyada hooyadeed)", "الجدة لأم", "Maternal grandmother"),
    "PAT_GM": ("Ayeeyo (aabbaha hooyadiis)", "الجدة لأب", "Paternal grandmother"),
    "SON": ("Wiilasha", "الأبناء", "Sons"),
    "DAUGHTER": ("Gabdhaha", "البنات", "Daughters"),
    "SONS_SON": ("Wiilasha wiilka", "أبناء الابن", "Son's sons"),
    "SONS_DAU": ("Gabdhaha wiilka", "بنات الابن", "Son's daughters"),
    "FULL_BRO": ("Walaalaha (aabe+hooyo)", "الإخوة الأشقاء", "Full brothers"),
    "FULL_SIS": ("Walaalaha dumar (aabe+hooyo)", "الأخوات الشقيقات", "Full sisters"),
    "CONS_BRO": ("Walaalaha aabbe", "الإخوة لأب", "Paternal brothers"),
    "CONS_SIS": ("Walaalaha dumar aabbe", "الأخوات لأب", "Paternal sisters"),
    "MAT_SIB": ("Walaalaha hooyo", "الإخوة لأم", "Maternal siblings"),
}

T = {
    "app": ("Xisaabiyaha Dhaxalka", "حاسبة المواريث", "Inheritance Calculator"),
    "sub": ("Madhhabka Shaafici", "المذهب الشافعي", "Shafi'i school"),
    "step1": ("Dhimasho & hanti", "المتوفى والتركة", "Deceased & estate"),
    "step2": ("Qoyska dhow", "الأسرة المباشرة", "Immediate family"),
    "step3": ("Qaraabo kale", "أقارب آخرون", "Other relatives"),
    "step4": ("Natiijo", "النتيجة", "Result"),
    "madhhab": ("Madhhabka", "المذهب", "School of law"),
    "madhhab_note": ("Shaafici ayaa hadda diyaar ah. Saddexda kale waa la dhisayaa marka xeerarkooda la xaqiijiyo.",
                     "الشافعي متاح الآن. بقية المذاهب بعد التحقق من أحكامها.",
                     "Shafi'i is available now. The others follow once their rules are verified."),
    "coming": ("Soo socda", "قريبا", "Coming"),
    "gender": ("Jinsiga dhintay", "جنس المتوفى", "Deceased's gender"),
    "male": ("Lab", "ذكر", "Male"), "female": ("Dheddig", "أنثى", "Female"),
    "gross": ("Hanti guud", "إجمالي التركة", "Gross estate"),
    "funeral": ("Kharashka aaska", "نفقات التجهيز", "Funeral costs"),
    "debts": ("Daymo", "الديون", "Debts"),
    "bequest": ("Dardaaran (ugu badnaan 1/3)", "الوصية (حتى الثلث)", "Bequest (max 1/3)"),
    "net": ("Hanti la qaybinayo", "صافي التركة", "Distributable estate"),
    "next": ("Xiga", "التالي", "Next"), "back": ("Dib", "رجوع", "Back"),
    "calc": ("Xisaabi", "احسب", "Calculate"), "new": ("Kiis cusub", "حالة جديدة", "New case"),
    "share": ("Koobi / wadaag", "نسخ التقرير", "Copy report"),
    "agnates_q": ("Ma jiraan adeerro, wiilasha walaalaha, ina-adeerro lab ah ama mawla?",
                  "هل يوجد أعمام أو أبناء إخوة أو أبناء أعمام أو مولى؟",
                  "Are there paternal uncles, brothers' sons, male cousins or a patron?"),
    "agnates_note": ("Aan lagu dhisin app-kan. Jawaab 'Maya' kaliya haddii aad hubto.",
                     "غير مبرمجين في هذه النسخة. أجب بلا فقط إذا كنت متأكدا.",
                     "Not encoded in this version. Answer No only if you are sure."),
    "treasury_q": ("Bayt al-maal ma habaysan yahay sida sharciga ah?",
                   "هل بيت المال منتظم وفق الشرع؟",
                   "Is the Bayt al-Mal administered according to Sharia?"),
    "treasury_note": ("Waxay saameysaa Radd-ka (qaybta hadhaaga).", "يؤثر على الرد.", "Affects Radd (return of surplus)."),
    "yes": ("Haa", "نعم", "Yes"), "no": ("Maya", "لا", "No"), "unanswered": ("Aan la jawaabin", "بدون إجابة", "Unanswered"),
    "limits": ("Wiilal, gabdho iyo walaalo xad ma leh. Ninka 1, xaasaska 4 ugu badnaan.",
               "لا حد لعدد الأبناء والبنات والإخوة. الزوج 1 والزوجات حتى 4.",
               "No limit on sons, daughters or siblings. Husband max 1, wives max 4."),
    "heir": ("Dhaxale", "الوارث", "Heir"), "count": ("Tirada", "العدد", "Count"),
    "fraction": ("Jajab", "الكسر", "Fraction"), "percent": ("Boqolkiiba", "النسبة", "Percent"),
    "amount": ("Qaddar", "المبلغ", "Amount"), "perperson": ("Qof kasta", "لكل فرد", "Per person"),
    "why": ("Maxaa sababta?", "لماذا؟", "Why this share?"),
    "ref": ("Ilaha: Minhaj al-Talibin iyo Tuhfat al-Muhtaj", "المصدر: منهاج الطالبين وتحفة المحتاج", "Source: Minhaj al-Talibin, Tuhfat al-Muhtaj"),
    "disclaimer": ("Qalab xisaab iyo waxbarasho. Cilmi-yaqaan Shaafici ha dib u eego.",
                   "أداة حساب وتعليم، ويُراجَع عند الحاجة من عالم شافعي.",
                   "A calculation and learning tool. Have a Shafi'i scholar review it."),
    "review_msg": ("Mas'aladan waxay u baahan tahay dib-u-eegis fiqhi ah.",
                   "هذه المسألة تحتاج إلى مراجعة فقهية.",
                   "This case requires fiqh review."),
    "err_msg": ("Gelinta waa khalad. Hubi tirooyinka.", "إدخال غير صحيح. راجع الأعداد.", "Invalid input. Check the numbers."),
    "w_bequest": ("Dardaaranku wuu ka badan yahay 1/3: lama dabaqin (wuxuu u baahan yahay oggolaansho dhaxlayaasha).",
                  "الوصية تزيد عن الثلث: لم تُطبَّق (تحتاج إجازة الورثة).",
                  "Bequest exceeds 1/3: not applied (needs the heirs' consent)."),
    "w_debts": ("Daymuhu wuu ka badan yihiin hantida.", "الديون تستغرق التركة.", "Debts exceed the estate."),
    "total": ("Wadarta la qaybiyay", "المجموع الموزع", "Total distributed"),
    "history": ("Taariikhda", "السجل", "History"),
}

STATUS = {
    "NORMAL": ("Qaybin caadi ah", "توزيع عادي", "Normal distribution"),
    "AWL": ("Cawl: qaybaha waa la dhimay", "عول: نقصت الأنصبة بالتناسب", "Awl: shares reduced proportionally"),
    "AWL (GRANDFATHER)": ("Cawl (awoowe)", "عول (الجد)", "Awl (grandfather)"),
    "RADD": ("Radd: hadhaaga waa la soo celiyay", "رد: عاد الفائض على أصحاب الفروض", "Radd: surplus returned"),
    "MUSHTARAKAH": ("Mushtarakah", "المشتركة", "Mushtarakah"),
    "AKDARIYYA": ("Akdariyya", "الأكدرية", "Akdariyya"),
    "GRANDFATHER WITH SIBLINGS": ("Awoowe iyo walaalo (muqaasama)", "الجد مع الإخوة (المقاسمة)", "Grandfather with siblings (muqasama)"),
}

STAT = {
    "FARD": ("Qayb go'an (fard)", "صاحب فرض", "Fixed share (fard)"),
    "BINAFS": ("Asabo (laftiisa)", "عصبة بالنفس", "Residuary (by himself)"),
    "BIGHAYR": ("Asabo (sabab qof kale)", "عصبة بالغير", "Residuary (through another)"),
    "MAAGHAYR": ("Asabo (la jirka gabdho)", "عصبة مع الغير", "Residuary (with daughters)"),
    "MUSHTARAKAH": ("Wadaag saddexalaha hooyo", "شريك في ثلث الأم", "Shares the maternal third"),
    "MUQASAMA": ("Muqaasama awoowe", "مقاسمة الجد", "Muqasama with grandfather"),
    "AKDARIYYA": ("Akdariyya", "الأكدرية", "Akdariyya"),
    "NONE": ("Ma helo", "لا يرث", "No share"),
}

WHY = {  # explanations by status; {frac} filled in
    "FARD": ("Wuxuu helay {frac} sababtoo ah shuruudaha qaybtan waa la buuxiyay.",
             "يرث {frac} لتحقق شروط هذا النصيب.",
             "Receives {frac} because the conditions for this share are met."),
    "BINAFS": ("Wuxuu qaataa hadhaaga ka dib qaybaha go'an.", "يأخذ الباقي بعد أصحاب الفروض.", "Takes the residue after the fixed shares."),
    "BIGHAYR": ("Wuxuu la wadaagaa walaalkiis/wiilkiisa hadhaaga, lab=laba dheddig.", "يشارك العاصب الباقي: للذكر مثل حظ الأنثيين.", "Shares the residue with the male heir: 2 to 1."),
    "MAAGHAYR": ("Gabdhaha jira awgood waxay qaadaneysaa hadhaaga.", "ترث الباقي تعصيبا مع البنات.", "Takes the residue as a residuary together with the daughters."),
    "MUSHTARAKAH": ("Wuxuu la wadaagaa walaalaha hooyo saddexalaha si siman (Shaafici/Maaliki).", "يشارك أولاد الأم في الثلث بالتساوي (الشافعية والمالكية).", "Shares the maternal siblings' third equally (Shafi'i/Maliki)."),
    "MUQASAMA": ("Awoowaha iyo walaalaha: kan ugu fiican muqaasama, saddexalaha hadhaaga ama lixaad hantida.", "الجد مع الإخوة: الأحظ من المقاسمة أو ثلث الباقي أو سدس التركة.", "Grandfather with siblings: best of muqasama, 1/3 of the remainder or 1/6 of the estate."),
    "AKDARIYYA": ("Akdariyya: 9 ayaa loo kordhiyay 27; awoowaha iyo walaasha waxay qaybsadaan 2:1.", "الأكدرية: تعول إلى 9 ثم 27 ويقتسم الجد والأخت أثلاثا.", "Akdariyya: raised from 9 to 27; grandfather and sister share 2:1."),
    "NONE": ("Xaaladdan ma dhaxlo.", "لا يرث في هذه الحالة.", "Does not inherit in this case."),
}

BLOCK = {
    "BY_FATHER": ("Aabbaha ayaa xayiray.", "محجوب بالأب.", "Blocked by the father."),
    "BY_MOTHER": ("Hooyada ayaa xayirtay.", "محجوبة بالأم.", "Blocked by the mother."),
    "BY_MOTHER_OR_FATHER": ("Hooyada ama aabbaha ayaa xayiray.", "محجوبة بالأم أو الأب.", "Blocked by the mother or the father."),
    "BY_SON": ("Wiilka ayaa xayiray.", "محجوب بالابن.", "Blocked by the son."),
    "BY_SON_OR_TWO_DAUGHTERS": ("Wiilka ama laba gabdhood (iyadoo wiil wiilka aan jirin) ayaa xayiray.",
                                "محجوبة بالابن أو ببنتين ولا معصب لها.", "Blocked by a son, or by two daughters with no son's son."),
    "BY_SON_FATHER_OR_GRANDFATHER": ("Wiilka, aabbaha ama awoowaha ayaa xayiray.", "محجوب بالابن أو الأب (أو الجد في غير المقاسمة).", "Blocked by a son or the father."),
    "BY_DESCENDANT_FATHER_OR_FULL_SIBLINGS": ("Farac, aabbe ama walaalo aabe+hooyo ayaa xayiray.", "محجوب بالفرع أو الأب أو الأشقاء.", "Blocked by a descendant, the father or full siblings."),
    "BY_DESCENDANT_FATHER_OR_GRANDFATHER": ("Farac, aabbaha ama awoowaha ayaa xayiray.", "محجوب بالفرع أو الأب أو الجد.", "Blocked by a descendant, the father or the grandfather."),
    "NOTHING_LEFT_AFTER_GRANDFATHER": ("Awoowaha iyo walaalaha aabe+hooyo ka dib wax ma hadhin.", "لم يبق شيء بعد الجد والأشقاء.", "Nothing is left after the grandfather and full siblings."),
    "INPUT_ERROR": ("Gelinta waa khalad.", "إدخال غير صحيح.", "Invalid input."),
}

def tr(table: dict, key: str, lang: str) -> str:
    i = LANGS.index(lang)
    return table[key][i]

def t(key: str, lang: str) -> str:
    return T[key][LANGS.index(lang)]


PERSON = {  # singular, used for "Wiil 1, Wiil 2..."
    "HUSBAND": ("Ninka", "الزوج", "Husband"), "WIFE": ("Xaas", "الزوجة", "Wife"),
    "FATHER": ("Aabbaha", "الأب", "Father"), "TRUE_GF": ("Awoowaha", "الجد", "Grandfather"),
    "MOTHER": ("Hooyada", "الأم", "Mother"), "MAT_GM": ("Ayeeyada (hooyo)", "الجدة لأم", "Maternal grandmother"),
    "PAT_GM": ("Ayeeyada (aabbe)", "الجدة لأب", "Paternal grandmother"),
    "SON": ("Wiil", "ابن", "Son"), "DAUGHTER": ("Gabadh", "بنت", "Daughter"),
    "SONS_SON": ("Wiilka wiilka", "ابن الابن", "Son's son"), "SONS_DAU": ("Gabadha wiilka", "بنت الابن", "Son's daughter"),
    "FULL_BRO": ("Walaal (aabe+hooyo)", "أخ شقيق", "Full brother"), "FULL_SIS": ("Walaashii (aabe+hooyo)", "أخت شقيقة", "Full sister"),
    "CONS_BRO": ("Walaalka aabbe", "أخ لأب", "Paternal brother"), "CONS_SIS": ("Walaashii aabbe", "أخت لأب", "Paternal sister"),
    "MAT_SIB": ("Walaal (hooyo)", "أخ/أخت لأم", "Maternal sibling"),
}

D = {
    "title": ("Sida loo kala helay", "كيف قُسمت التركة", "How the shares were derived"),
    "hint": ("Taabo tallaabo kasta si aad u aragto sababta.", "اضغط على كل خطوة لترى السبب.", "Tap each step to see why."),
    "each": ("Qof kasta wuxuu helay", "ما ناله كل فرد", "What each person received"),
    "fixed": ("Qaybaha go'an", "الفروض", "Fixed shares"),
    "resid": ("Hadhaaga", "الباقي", "The residue"),
    "base": ("Asl iyo tasheeh", "الأصل والتصحيح", "Base and correction"),
    "units": ("Qaybaha qof kasta", "أسهم كل فرد", "Each person's units"),
    "check": ("Hubin", "التحقق", "Check"),
    "special": ("Xaalad gaar ah", "حالة خاصة", "Special case"),
    "none_fixed": ("Qayb go'an ma jirto.", "لا توجد فروض.", "There are no fixed shares."),
    "resid_body": ("1 - {fixed} = {res}. Waxaa qaata: {who}.", "1 - {fixed} = {res}. يأخذه: {who}.", "1 - {fixed} = {res}. It goes to: {who}."),
    "base_k1": ("Asl = {asl}. Tasheeh looma baahna.", "الأصل = {asl}. لا حاجة إلى تصحيح.", "Base = {asl}. No correction needed."),
    "base_k": ("Asl = {asl}. Qaybaha qaar kuma qaybsamaan si siman, ka dibna ku dhufo {k} -> asl cusub = {n}.",
               "الأصل = {asl}. بعض الأنصبة لا تنقسم على الرؤوس، فنضرب في {k} فيصير الأصل = {n}.",
               "Base = {asl}. Some shares do not divide evenly among the heads, so multiply by {k} -> new base = {n}."),
    "units_line": ("{name}: {u} qayb oo ka mid ah {n} ({each} qof kasta)", "{name}: {u} سهم من {n} ({each} لكل فرد)", "{name}: {u} of {n} units ({each} each)"),
    "check_body": ("{sum} = {n}  ✓", "{sum} = {n}  ✓", "{sum} = {n}  ✓"),
}
