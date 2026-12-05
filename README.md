# Xisaabiyaha Dhaxalka (APK) - Shaafici

Calculation engine in **Python** (exact `fractions.Fraction`, no floats) + a minimal **Material 3** UI (Flet, green and white, Inter font).
Somali (default), Arabic (RTL) and English.

## Status - read first
- `src/engine/` (fiqh + money) and `src/presenter.py`: **60 tests pass** (`python -m unittest discover -s tests -v`).
- `src/main.py` (UI): the logic is smoke-tested with a fake `flet`, but it has **not been run on a real Flet install or a phone**, and **no .apk was built here** (no Android SDK / network in the build sandbox). Build it with the steps below and report any layout issue.
- Only the **Shafi'i** school is implemented. Hanafi, Maliki and Hanbali appear as disabled cards on purpose: their rules are not verified yet.

## Build the APK
1. Push this folder to a GitHub repository.
2. Actions tab -> "Build APK" -> Run workflow (it runs the tests first). Download `dhaxal-apk`.
3. Or locally: install Flutter + Android SDK, then `pip install flet==0.28.3` and `flet build apk`.
Try on desktop first: `pip install flet==0.28.3 && cd src && python main.py`.

## What the engine encodes (Shafi'i)
Fixed shares, hajb, asabah (bi-nafs / bi-ghayr / ma'a al-ghayr), awl, radd (switch: is the Bayt al-Mal orderly?), Gharrawayn,
Mushtarakah, grandfather with siblings (best of muqasama / 1/3 / 1/6, mu'adda, awl, Akdariyya), mother with grandfather keeps 1/3.
Estate order: funeral, debts, bequest capped at 1/3. Money is allocated by largest remainder so the amounts add up exactly.

## Sources
Minhaj al-Talibin (al-Nawawi) with Tuhfat al-Muhtaj (Ibn Hajar), as condensed in *Mukhtasar Tuhfat al-Muhtaj bi-Sharh al-Minhaj*
(Mustafa Sumayt, Markaz al-Nur, 2008), vol. 3: p.20 (hajb, grandmothers), p.23 (parents), pp.28-30 (grandfather and siblings, Akdariyya).
Mushtarakah (Shafi'i/Maliki apply tashrik) and the later Shafi'i radd position come from secondary sources only (IslamQA, Islamweb, Shamela excerpts): **needs checking in Mughni al-Muhtaj**.
Please confirm against your own copy before relying on a ruling.

## Not supported (the app says REVIEW REQUIRED or does not ask)
Uncles, nephews, cousins, patron (a question forces review when a surplus exists); grandmothers beyond the nearest of each side;
descendants below son's son; pregnancy, missing person, simultaneous deaths, khuntha, successive inheritance (munasakhat).

## Design
Material 3, seed green `#1B7F4B`, white background, Inter (bundled in `src/assets/fonts`, OFL). Arabic uses the device's Arabic font.
Rules: one accent, no decoration, tinted green only for the estate summary and the selected school, amber for review, red for invalid input.
