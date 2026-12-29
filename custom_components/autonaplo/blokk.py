"""Uzemanyag-blokk ertelmezese OCR-sorokbol. Csak szabalyok, kulso hivas nelkul."""
from __future__ import annotations
import re
import unicodedata

LANCOK = [
    ("M-Petrol", r"\bM[\s\-.]*PETROL|MOBIL\s*PETROL"),
    ("Auchan", r"AUCHAN|\bMH\s*BENZINKUT|SMART\s*DIESEL\s*CSAK"),
    ("Orlen", r"ORLEN"),
    ("OMV", r"\bOMV"),
    ("Shell", r"SHELL"),
    ("MOL", r"\bMOL\b|\bMOL[\s\-.]*(NYRT|PLUS|MOVE|KISKER)"),
    ("JET", r"\bJET\b"),
    ("Slovnaft", r"SLOVNAFT"),
    ("Petrom", r"\bPETROM\b"),
    ("Rompetrol", r"ROMPETROL"),
    ("Lukoil", r"LUKOIL"),
    ("Aral", r"\bARAL\b"),
    ("Eni", r"\bENI\b|\bAGIP\b"),
    ("Avia", r"\bAVIA\b"),
    ("Esso", r"\bESSO\b"),
]
UZEMANYAG = [
    ("Dízel", r"DIESEL|DIZEL|GAZOLAJ|\bB7\b"),
    ("LPG", r"\bLPG\b|AUTOGAZ"),
    ("Benzin", r"[BE]ENZIN|^\W*(EURO)?SUPER(\s*(E10|PLUS|BLEIFREI))?(?=\s*(\W|$))|\bSUPER\s*(95|98|100)\b|\bE10\b|\bE5\b|\b(95|98|99|100)\b(?=.*(EVO|MAX|V-?POWER|FUEL|OKTAN|ESZ|EFECTA|VERVA))|(EVO|MAXXMOTION|V-?POWER|FUELSAVE|EFECTA|VERVA).*\b(95|98|99|100)\b"),
]
NUM = re.compile(r"(?<![\d.,])(\d{1,3}(?:[ .]\d{3})+(?:,\d{1,3})?|\d+(?:[.,]\d{1,3})?)(?![\d])")
DATUM = re.compile(r"(20\d\d)[.\-/ ]+(\d{1,2})[.\-/ ]+(\d{1,2})")
DATUM2 = re.compile(r"(?<!\d)(\d{1,2})[.\-/] ?(\d{1,2})[.\-/] ?(20\d\d)")  # 02.05.2026
IDO = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)")


NEM_VONT = "Kedvezmény is van a blokkon, de nem tudtam biztosan levonni. Az üzemanyag fizetett árát írd be."


def _nagy(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).upper()


def _szamok(sor: str) -> list[tuple[float, bool]]:
    """(ertek, volt-e tizedes) parok; a ketertelmu alakokat mindket modon."""
    ki = []
    # OCR: szokoz a tizedesvesszo korul
    sor = re.sub(r"(\d)\s*([.,])\s+(\d)", r"\1\2\3", sor)
    for m in NUM.finditer(sor):
        t = m.group(1)
        if re.fullmatch(r"\d{1,3}(?:[ .]\d{3})+(?:,\d{1,3})?", t):
            ki.append((float(re.sub(r"[ .]", "", t).replace(",", ".")), "," in t))
            if t.count(".") == 1 and " " not in t:
                ki.append((float(t.replace(",", "")), True))  # 35.420 = 35,42
            if " " in t:  # ket kulon szam is lehet
                ki += [(float(x), False) for x in t.split(" ") if x.replace(".", "", 1).isdigit()]
        else:
            ki.append((float(t.replace(",", ".")), bool(re.search(r"[.,]", t))))
    return ki


def _uzemanyag(sorok: list[str], itt: int | None = None) -> str | None:
    """Az üzemanyag neve. Reklámsorból nem veszi, és a literhez közelebbi nyer."""
    ki = [(abs(i - itt) if itt is not None else 0, j, n) for i, s in enumerate(sorok) for j, (n, r) in enumerate(UZEMANYAG)
          if re.search(r, s) and not re.search(r"CSAK N|KAPHAT|PROBALJ|BENZINKUT", s)]
    return min(ki)[2] if ki else None


def _kedvezmeny(sorok: list[str], tol: int, fuel: float) -> float | None:
    """Az üzemanyagra adott engedmény. None, ha a tételek nem adják ki a végösszeget."""
    veg = next((i for i in range(tol + 1, len(sorok)) if re.search(r"OSSZES|FIZETEND", sorok[i])), None)
    if veg is None:
        return None
    fizetve = {v for s in sorok[veg:veg + 3] for v, _ in _szamok(s) if v >= 500}
    tetel = []
    for s in sorok[tol + 1:veg]:
        if m := re.search(r"(-?)\s?(\d{1,3}(?: \d{3})+|\d{1,6})\s?E?\s*[A-E][O0-9]{2}\b", s):
            tetel.append((-1 if m[1] else 1) * float(m[2].replace(" ", "")))
    ki = 0.0
    for t in tetel:
        if t > 0:
            break
        ki -= t
    if ki >= fuel * 0.5 or not any(abs(fuel + sum(tetel) - f) <= 3 for f in fizetve):
        return None
    return ki


def _euro(szam: list) -> tuple | None:
    """Eurós blokk: a literár három tizedes, a szorzatnak centre ki kell jönnie."""
    jo = []
    for i, l, tiz, ls in szam:
        if not tiz or not 1 <= l <= 150:
            continue
        for j, a, atiz, asor in szam:
            if not atiz or not 0.5 <= a <= 3.5 or not re.search(r"\d[.,]\d{3}(?!\d)", asor):
                continue
            for h, o, otiz, _ in szam:
                if otiz and o >= 1 and abs(l * a - o) <= 0.006 + 0.0051 * a:
                    pont = -20 * abs(l * a - o) - 0.3 * (abs(i - j) + abs(i - h)) + 4 * bool(re.search(r"\d\s*(L|LITER|1)\b", ls)) + 2 * bool(re.search(r"/\s*L|€|EUR", asor))
                    jo.append((pont, l, a, o, i))
    return max(jo)[1:] if jo else None


def ertelmez(sorok: list[str]) -> dict:
    tiszta = [_nagy(s) for s in sorok]
    egesz = "\n".join(tiszta)
    er = {"kut": None, "uzemanyag": None, "datum": None, "ido": None,
          "liter": None, "egysegar": None, "osszeg": None, "kedvezmeny": None, "deviza": None,
          "biztos": False, "figyelmeztetes": []}
    er["kut"] = next((n for n, r in LANCOK if re.search(r, egesz)), None)
    er["uzemanyag"] = _uzemanyag(tiszta)
    if m := DATUM.search(egesz):
        e, h, n = map(int, m.groups())
        if 1 <= h <= 12 and 1 <= n <= 31:
            er["datum"] = f"{e:04d}-{h:02d}-{n:02d}"
    elif m := DATUM2.search(egesz):
        n, h, e = map(int, m.groups())
        if 1 <= h <= 12 and 1 <= n <= 31:
            er["datum"] = f"{e:04d}-{h:02d}-{n:02d}"
    if m := IDO.search(DATUM2.sub(" ", DATUM.sub(" ", egesz))):  # az OCR egybeirhatja: 2026.10.2318:47
        er["ido"] = f"{int(m[1]):02d}:{m[2]}"

    szam = []
    for i, s in enumerate(tiszta):
        if DATUM.search(s) or DATUM2.search(s) or re.search(r"ADOSZ|\bAP\b|NYUGTASZ|TEL[:.]|AFA", s):
            continue
        for v, tiz in _szamok(s):
            szam.append((i, v, tiz, s))
    liter = [x for x in szam if x[2] and 1 <= x[1] <= 150]
    ar = [x for x in szam if 300 <= x[1] <= 1200]
    ossz = [x for x in szam if 500 <= x[1] <= 180000]
    jo = []
    for l in liter:
        for a in ar:
            if a is l:
                continue
            for o in ossz:
                if o is a:
                    continue
                elt = abs(l[1] * a[1] - o[1])
                if elt > max(2.6, 0.006 * a[1]):  # 5 Ft-os kerekites / ket tizedes
                    continue
                pont = -elt - 0.3 * (abs(l[0] - a[0]) + abs(l[0] - o[0]))
                pont += 4 * bool(re.search(r"\d\s*(L|LITER)\b", l[3]))
                pont += 2 * bool(re.search(r"/\s*L|FT", a[3]))
                jo.append((pont, l[1], a[1], o[1], l[0], o[0]))
    if jo:
        _, er["liter"], er["egysegar"], er["osszeg"], ls, os_ = max(jo)
        er["biztos"], er["deviza"] = True, "HUF"
        er["uzemanyag"] = _uzemanyag(tiszta, ls) or er["uzemanyag"]
        k = _kedvezmeny(tiszta, max(ls, os_), er["osszeg"])
        if k:
            er["kedvezmeny"], er["osszeg"] = k, er["osszeg"] - k
        elif k is None and any(re.search(r"OSSZES|FIZETEND", s) and 500 <= max((v for v, _ in _szamok(s)), default=0) < er["osszeg"] - 5 for s in tiszta[max(ls, os_) + 1:]):
            er["biztos"] = False
            er["figyelmeztetes"].append(NEM_VONT)
        elif k is None and any(re.search(r"ENGEDM|KEDVEZM|KUPON", s) and re.search(r"(^|\s)-\s?\d", " ".join(tiszta[max(0, i - 1):i + 2])) for i, s in enumerate(tiszta)):
            er["biztos"] = False
            er["figyelmeztetes"].append(NEM_VONT)
        return er
    if re.search(r"€|\bEUR", egesz) and (e := _euro(szam)):
        er["liter"], er["egysegar"], er["osszeg"], ls = e
        er["biztos"], er["deviza"], er["uzemanyag"] = True, "EUR", _uzemanyag(tiszta, ls)
        return er
    er["figyelmeztetes"].append("A liter × egységár nem adja ki egyik összeget sem, ellenőrizd.")
    lj = [x for x in liter if re.search(r"\d\s*(L|LITER)\b", x[3])]
    if lj:
        er["liter"] = lj[0][1]
    fiz = [x for x in ossz if re.search(r"OSSZ|FIZET|BANKK", x[3])]
    if fiz:
        er["osszeg"] = max(x[1] for x in fiz)
    return er
