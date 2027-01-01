"""Számítások. Nincs benne Home Assistant, így önállóan tesztelhető."""
from __future__ import annotations

from bisect import bisect_right
from calendar import monthrange
from datetime import date, datetime, timedelta
import re
from html import unescape
from statistics import median
from math import asin, cos, radians, sin, sqrt

MAX_PONTOSSAG = 80  # m, ennél pontatlanabb helyzetet eldobunk
MIN_LEPES = 20  # m, ennél kisebb elmozdulás álló autó remegése
MAX_SEBESSEG = 230  # km/h, e fölött GPS-ugrás
HEZAG_KM = 3.0  # ekkora lyuk fölött a táv csak becslés


def tav_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Két koordináta távolsága méterben."""
    la1, lo1, la2, lo2 = map(radians, (*a, *b))
    h = sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2
    return 12742000 * asin(sqrt(min(1, h)))


def honap_plusz(nap: date, ho: int) -> date:
    """Naptári hónapok hozzáadása, a hónap végét tartva."""
    ossz = nap.year * 12 + nap.month - 1 + ho
    ev, honap = divmod(ossz, 12)
    return date(ev, honap + 1, min(nap.day, monthrange(ev, honap + 1)[1]))


def rendez(tankolasok: list[dict]) -> list[dict]:
    """Dátum, majd km szerint növekvő sorrend."""
    return sorted(tankolasok, key=lambda t: (t["datum"], t.get("km") or 0, t.get("ido") or ""))


def kerek(x: float, kicsi: int = 3) -> float:
    """Egységár: forintnál és dinárnál egy, eurónál és lejnél három tizedes."""
    return round(x, 1 if x >= 20 else kicsi)


def fogyasztas(tankolasok: list[dict], ingyen: bool = False) -> dict:
    """Tele tanktól tele tankig számol. Az első km-es bejegyzés csak kiindulópont, mínusz sosem jön ki."""
    # ár nélküli tankolásnál csak fogyasztás van; töltésnél a 0 valódi, ingyenes töltés
    sorok, bazis, liter, ft, elozo, aras = [], None, 0.0, 0.0, None, True
    o_km = o_l = o_ft = ft_km = 0.0
    for t in rendez(tankolasok):
        if t.get("kimaradt"):
            # hiányzik egy tankolás: innen új mérés indul, a liter nem folyik át
            bazis, liter, ft, aras = None, 0.0, 0.0, True
        s = {**t, "tav": None, "fogyasztas": None, "ft_km": None, "kiindulo": False}
        km = t.get("km")
        rossz = km is not None and elozo is not None and km < elozo
        if km is not None and not rossz:
            if elozo is not None:
                s["tav"] = km - elozo
            elozo = km
        s["km_hiba"] = rossz
        liter += t["liter"]
        ft += t["osszeg"]
        aras = aras and (ingyen or t["osszeg"] > 0)
        if t.get("tele", True) and km is not None and not rossz:
            if bazis is None:
                s["kiindulo"] = True
            elif km > bazis:
                d = km - bazis
                s["fogyasztas"] = round(liter / d * 100, 2)
                if aras:
                    s["ft_km"] = kerek(ft / d, 4)
                    o_ft, ft_km = o_ft + ft, ft_km + d
                o_km, o_l = o_km + d, o_l + liter
            bazis, liter, ft, aras = km, 0.0, 0.0, True
        sorok.append(s)
    return {
        "sorok": sorok,
        "atlag": round(o_l / o_km * 100, 2) if o_km else None,
        "ft_km": kerek(o_ft / ft_km, 4) if ft_km else None,
    }


def km_figyelmeztetes(uj: float | None, tankolasok: list[dict], datum: str) -> tuple | None:
    """Gyanús óraállás jelzése a dátum szerinti szomszédokhoz képest."""
    if uj is None:
        return None
    korabbi = [t["km"] for t in tankolasok if t.get("km") is not None and t["datum"] <= datum]
    kesobbi = [t["km"] for t in tankolasok if t.get("km") is not None and t["datum"] > datum]
    if korabbi and uj < max(korabbi):
        return "Kisebb, mint az előző óraállás ({0} km).", max(korabbi)
    if kesobbi and uj > min(kesobbi):
        return "Nagyobb, mint egy későbbi óraállás ({0} km).", min(kesobbi)
    if korabbi and uj - max(korabbi) > 3000:
        return "{0} km telt el az előző bejegyzés óta. Biztos?", uj - max(korabbi)
    return None


def utolso_km(adat: dict) -> tuple[int | None, str | None]:
    """A legfrissebb rögzített óraállás és dátuma."""
    jo = [(x["datum"], x["km"]) for k in ("tankolas", "toltes", "koltseg", "oraallas") for x in adat.get(k, []) if x.get("km") is not None]
    if not jo:
        return None, None
    # az elírt, visszafelé ugró állást kihagyjuk
    d, km = min(jo)
    for uj_d, uj_km in sorted(jo):
        if uj_km >= km:
            d, km = uj_d, uj_km
    return km, d


def becsult_km(adat: dict) -> int | None:
    """Rögzített állás + az azóta naplózott utak."""
    km, d = utolso_km(adat)
    if km is None:
        return None
    return round(km + sum(u["tav"] for u in adat.get("utak", []) if u["kezd"][:10] > d))


def km_akkor(adat: dict, nap: str, ma: str, most: int | None) -> int | None:
    """Mennyi km volt az autóban egy korábbi napon: a két szomszédos rögzített állásból arányosan."""
    if nap >= ma:
        return most
    jo = sorted({(x["datum"], x["km"]) for k in ("tankolas", "toltes", "koltseg", "oraallas") for x in adat.get(k, []) if x.get("km") is not None})
    # a leghosszabb nem csökkenő sor marad, így egy elírt állás nem viszi el a becslést
    veg, vegi, elozo = [], [], []
    for i, (_, km) in enumerate(jo):
        h = bisect_right(veg, km)
        elozo.append(vegi[h - 1] if h else None)
        veg[h:h + 1], vegi[h:h + 1] = [km], [i]
    sor, i = [], vegi[-1] if vegi else None
    while i is not None:
        sor.append(jo[i])
        i = elozo[i]
    sor.reverse()
    if most is not None and (not sor or (sor[-1][0] < ma and most >= sor[-1][1])):
        sor.append((ma, most))
    elott, utan = [x for x in sor if x[0] <= nap], [x for x in sor if x[0] > nap]
    if not elott:
        return None
    (d1, k1) = elott[-1]
    if d1 == nap or not utan:
        return k1
    (d2, k2), n = utan[0], lambda x: date.fromisoformat(x).toordinal()
    return round(k1 + (k2 - k1) * (n(nap) - n(d1)) / (n(d2) - n(d1)))


def emlekezteto_allapot(e: dict, ma: date, km: int | None) -> dict:
    """Hátralévő nap és km, valamint a sürgősség."""
    nap = (date.fromisoformat(e["datum"]) - ma).days if e.get("datum") else None
    hkm = e["km"] - km if e.get("km") is not None and km is not None else None
    fnap, fkm = e.get("figy_nap", 30), e.get("figy_km", 1000)
    if (nap is not None and nap < 0) or (hkm is not None and hkm < 0):
        all_ = "lejart"
    elif (nap is not None and nap <= fnap) or (hkm is not None and hkm <= fkm):
        all_ = "hamarosan"
    else:
        all_ = "rendben"
    arany = []
    if nap is not None:
        arany.append(nap / max(30.4 * (e.get("ismet_ho") or 12), 1))
    if hkm is not None:
        arany.append(hkm / max(e.get("ismet_km") or 15000, 1))
    return {**e, "nap": nap, "hatra_km": hkm, "allapot": all_, "arany": max(0.0, min(1.0, min(arany))) if arany else 0.0}


def kovetkezo(e: dict, datum: date, km: int | None) -> dict | None:
    """Elvégzett teendő következő esedékessége, vagy None, ha nem ismétlődik."""
    if not e.get("ismet_ho") and not e.get("ismet_km"):
        return None
    uj = {k: v for k, v in e.items() if k != "szolt"}
    uj["datum"] = honap_plusz(datum, e["ismet_ho"]).isoformat() if e.get("ismet_ho") else None
    uj["km"] = km + e["ismet_km"] if e.get("ismet_km") and km is not None else None
    return uj


def ertesitendo(e: dict) -> str | None:
    """Melyik küszöbnél kell szólni. Egy küszöbnél csak egyszer."""
    n, k = e.get("nap"), e.get("hatra_km")
    szint = None
    if (n is not None and n < 0) or (k is not None and k < 0):
        szint = "lejart"
    elif (n is not None and n <= 1) or (k is not None and k <= 100):
        szint = "1"
    elif (n is not None and n <= 7) or (k is not None and k <= 300):
        szint = "7"
    elif e["allapot"] == "hamarosan":
        szint = "elore"
    rang = ["elore", "7", "1", "lejart"]
    volt = e.get("szolt")
    if szint and (volt not in rang or rang.index(szint) > rang.index(volt)):
        return szint
    return None


def havi_koltseg(adat: dict) -> dict[str, dict]:
    """Havi bontás: {"2026-06": {"uzemanyag":…, "szerviz":…, "biztositas":…, "egyeb":…, "km":…}}"""
    ki: dict[str, dict] = {}

    def ho(d: str) -> dict:
        return ki.setdefault(d[:7], {"uzemanyag": 0, "szerviz": 0, "biztositas": 0, "parkolas": 0, "egyeb": 0, "km": 0})

    # a plug-in hibrid két listája közös kilométerórán fut
    elozo = None
    for s in rendez([*adat.get("tankolas", []), *adat.get("toltes", [])]):
        ho(s["datum"])["uzemanyag"] += s["osszeg"]
        km = s.get("km")
        if km is not None and (elozo is None or km >= elozo):
            ho(s["datum"])["km"] += km - elozo if elozo is not None else 0
            elozo = km
    for k in adat.get("koltseg", []):
        ho(k["datum"])[k["kat"]] += k["osszeg"]
    return {h: {k: round(x, 2) for k, x in v.items()} for h, v in sorted(ki.items())}


def _tiszta_level(szoveg: str) -> str:
    s = unescape(re.sub(r"(?is)<(style|script)\b.*?</\1>|<[^>]+>", " ", szoveg))
    return re.sub(r"\s+", " ", s.replace("\u00a0", " "))


def _ertek(s: str) -> float:
    s = s.replace(" ", "")
    if "," in s and "." in s:
        t = max(s.rfind(","), s.rfind("."))
        s = re.sub(r"[.,]", "", s[:t]) + "." + s[t + 1:]
    elif re.fullmatch(r"\d{1,3}([.,]\d{3})+", s):
        s = re.sub(r"[.,]", "", s)
    return float(s.replace(",", "."))


TOLTES_SZO = r"tölt|e-mob|emob|charg|laden|ladevorgang|nabíj|nabij|încărc|incarc|punjen|driv\W?e\.?on|ionity|plugee|mobiliti|\bedri\b"
TOLTOK = ("Ionity", "Tesla", "Mobiliti", "MOL Plugee", "Plugee", "EDRI", "E.ON", "Shell Recharge", "Parkl", "Polyfazer", "OMV", "GreenWay", "ZSE Drive", "Eldrive", "EnBW", "Chargemap", "Elli", "Lidl", "ELMŰ")


def _szokozos_brutto(s: str) -> set[float]:
    """„3 560 961 4 521”: szóközös ezreseknél az nettó + áfa = bruttó dönti el, hol vannak a határok."""
    ki = set()
    for m in re.findall(r"(?<![\d.,/-])\d{1,3}(?: \d{1,3}){2,8}(?![\d.,/-])", s):
        t = m.split(" ")
        for a in range(len(t)):
            for b in range(a + 1, min(a + 4, len(t))):
                for c in range(b + 1, min(b + 4, len(t))):
                    for d in range(c + 1, min(c + 4, len(t)) + 1):
                        r = [t[a:b], t[b:c], t[c:d]]
                        if any(len(x) != 3 for g in r for x in g[1:]) or any(g[0].startswith("0") for g in r):
                            continue
                        n, v, o = (int("".join(g)) for g in r)
                        if n >= 100 and 0.05 <= v / n <= 0.3 and abs(n + v - o) <= 1:
                            ki.add(float(o))
    return ki


def toltes_lista(szoveg: str) -> list[dict]:
    """A Mobiliti „Sikeres fizetés” értesítései. Egy képernyőképen több töltés is lehet."""
    s, ki = _tiszta_level(szoveg), []
    minta = (r"(20\d\d)\. ?(\d{1,2})\. ?(\d{1,2})\.? ?[\d:]{4,8}-?\s?kor leáll\w+ töltésed után\. ?Összeg: ?([\d ]{1,9}) ?Ft"
             r".{0,60}?energia: ?(\d{1,3}(?:[.,]\d{1,3})?) ?kWh")
    for e, h, n, ft, kwh in re.findall(minta, s, re.I):
        k, o = _ertek(kwh), int(ft.replace(" ", "") or 0)
        try:
            nap = date(int(e), int(h), int(n)).isoformat()
        except ValueError:
            continue
        # eltakart tizedes: 19 kWh és 4828 Ft még hihető lenne, ezért az egész számot nem fogadja el
        if re.search(r"[.,]", kwh) and 0.3 <= k <= 250 and 20 <= o / k <= 1500 and not any(x["datum"] == nap and x["liter"] == round(k, 2) for x in ki):
            ki.append({"liter": round(k, 2), "osszeg": float(o), "kut": "Mobiliti", "datum": nap})
    return ki


def _tesla(s: str) -> dict | None:
    """Tesla-számla: angol számírás (2,657.18), a tételsor nettó, a végösszeg külön áll."""
    penz = r"(\d{1,3}(?:,\d{3})*\.\d{2})(?!\d)"
    if not re.search(r"\bTesla\b", s) or not (v := re.search(r"\((HUF|EUR|RON|CZK|PLN)\)\s*" + penz + r"(?=\s*(?:K[óo]d|Code|$|[A-Z]))", s)):
        return None
    ertek = lambda x: float(x.replace(",", ""))  # noqa: E731
    sorok = re.findall(r"(20\d\d[/.\-]\d{1,2}[/.\-]\d{1,2})[^/]{0,40}?\d+\.\d+\s*/\s*kWh\s*(\d+(?:\.\d+)?)\s*kWh", s)
    osszegek = {ertek(x) for x in re.findall(penz, s)}
    veg = ertek(v[2])
    # nettó + áfa = végösszeg, és egy számlán csak egy nap töltése lehet
    if not sorok or len({n for n, _ in sorok}) != 1 or not any(abs(a + b - veg) <= 0.02 for a in osszegek for b in osszegek if 0.05 <= b / max(a, 0.01) <= 0.3):
        return None
    try:
        nap = date(*map(int, re.split(r"\D", sorok[0][0]))).isoformat()
    except ValueError:
        return None
    k = round(sum(float(x) for _, x in sorok), 2)
    return {"liter": k, "osszeg": float(round(veg)) if v[1] == "HUF" else veg, "kut": "Tesla", "datum": nap} if 0.3 <= k <= 250 else None


def toltes_levelbol(szoveg: str) -> dict | None:
    """kWh, összeg és szolgáltató egy nyilvános töltés leveléből. Kétes levélnél semmit nem ad."""
    s = _tiszta_level(szoveg)
    if not re.search(TOLTES_SZO, s, re.I):
        return None
    if lista := toltes_lista(szoveg):
        return lista[0]
    if t := _tesla(s):
        return t
    szam, pn = r"(\d{1,3}(?:[ .]\d{3})+(?:,\d{1,2})?|\d+(?:[.,]\d{1,4})?)", r"(?:Ft|HUF|€|EUR|RON|lei|RSD|din)"
    kwh = {_ertek(m) for m in re.findall(r"(?<![\d.,])(\d{1,3}(?:[.,]\d{1,3})?)\s*kWh\b", re.sub(r"/\s*(?:1\s*)?kWh", " ", s))}
    # három tizedesnél a pont vagy vessző tizedesjel: 18,452 kWh
    kwh = {k / 1000 if k >= 1000 else k for k in kwh if k}
    # az „1 kWh” a számlán az egységár alapja
    kwh = kwh - {1.0} or kwh
    ar = [_ertek(m) for m in re.findall(szam + r"\s*" + pn + r"\s*/\s*kWh", s)]
    maradek = re.sub(szam + r"\s*" + pn + r"\s*/\s*(?:kWh|perc|min|h)\b", " ", s)
    pari = r"(?:(?<![\d.,])" + szam + r"\s*" + pn + r"(?!\w)|" + r"(?:€|EUR|HUF|RON|RSD)\s*" + szam + ")"
    osszegek = [_ertek(a or b) for a, b in re.findall(pari, maradek)]
    kulcs = [x for a, b in re.findall(r"(?:végösszeg|fizetendő|összesen|bruttó|total|gesamt\w*|spolu|ukupno)[^\d€]{0,40}?" + pari, maradek, re.I) if (x := _ertek(a or b))]
    hol = next((t for t in TOLTOK if t.lower() in s.lower()), "")
    # Parkl nyugta: a helyszín neve a cím alatt
    if not hol and (m := re.search(r"ELEKTROMOS\W{0,4}TÖLTÉS\s+(.{3,40}?)\s+Töltő\s+\d", s)):
        hol = m[1]
    # Számla: nettó + áfa = bruttó. A „fizetendő” itt gyakran 0, mert már kifizették.
    sz = [_ertek(m) for m in re.findall(r"(?<![\d.,/-])(\d{1,3}(?:\.\d{3})+(?:,\d{1,2})?|\d+(?:[.,]\d{2})?)(?![\d.,/-])", s)]
    # egymás melletti nettó, áfa, bruttó; az áfakulcs 5 és 30% között
    brutto = {c for n, v, c in zip(sz, sz[1:], sz[2:]) if n > 0 and 0.05 <= v / n <= 0.3 and abs(n + v - c) <= max(0.02, 0.0005 * c)}
    if not brutto:
        brutto = _szokozos_brutto(s)
    jo = [(k, o) for k in kwh for a in ar for o in osszegek if o and abs(k * a - o) <= max(0.02 * o, 0.02)]
    if len(kwh) == 1 and brutto:
        jo = [(next(iter(kwh)), max(brutto))]
    if len(set(jo)) != 1:
        jo = [(next(iter(kwh)), max(kulcs))] if len(kwh) == 1 and kulcs else []
    # app képernyőkép: egyetlen kWh és egyetlen összeg, hihető egységárral
    egy = {o for o in osszegek if o}
    if not jo and len(kwh) == 1 and len(egy) == 1:
        k, o = next(iter(kwh)), next(iter(egy))
        jo = [(k, o)] if k and (0.05 <= o / k <= 3 or 20 <= o / k <= 1500) else []
    if not jo or not 0.3 <= jo[0][0] <= 250:
        return None
    nap = None
    if m := re.search(r"(?:teljesítés|kelte|dátum|date|datum|dátum)[^\d]{0,20}(20\d\d)[.\-/ ]+(\d{1,2})[.\-/ ]+(\d{1,2})", s, re.I) or re.search(r"(20\d\d)[.\-/] ?(\d{1,2})[.\-/] ?(\d{1,2})", s):
        try:
            nap = date(*map(int, m.groups())).isoformat()
        except ValueError:
            pass
    return {"liter": round(jo[0][0], 2), "osszeg": jo[0][1], "kut": hol, "datum": nap}


def kozos_km_ar(tank: list[dict], tolt: list[dict]) -> float | None:
    """Plug-in hibrid: benzin és áram együtt egy kilométerre. Az első bejegyzés csak kiindulópont."""
    s = rendez([*tank, *tolt])
    km = [x["km"] for x in s if x.get("km") is not None]
    if len(km) < 2 or max(km) <= km[0]:
        return None
    i = next(i for i, x in enumerate(s) if x.get("km") is not None)
    return kerek(sum(x["osszeg"] for x in s[i + 1:]) / (max(km) - km[0]), 4)


def megugrott(sorok: list[dict]) -> dict | None:
    """Tartósan nőtt-e a fogyasztás: az utolsó három mérés a korábbiak közepéhez képest."""
    f = [s for s in sorok if s.get("fogyasztas")]
    if len(f) < 8:
        return None
    uj, regi = f[-3:], [s["fogyasztas"] for s in f[-13:-3]]
    most, eddig = sum(s["fogyasztas"] for s in uj) / 3, median(regi)
    # mindhárom mérés legyen magas, egyetlen kiugró tank még nem baj
    if most < eddig * 1.15 or min(s["fogyasztas"] for s in uj) < eddig * 1.07:
        return None
    return {"most": round(most, 1), "eddig": round(eddig, 1), "szazalek": round((most / eddig - 1) * 100)}


def hatotav(sorok: list[dict], atlag: float | None, kapacitas: float | None, km: int | None) -> dict | None:
    """Mennyit mehet még a tankkal az utolsó teletankolás óta."""
    if not atlag or not kapacitas or km is None:
        return None
    i = next((i for i in range(len(sorok) - 1, -1, -1) if sorok[i].get("tele", True) and sorok[i].get("km") is not None and not sorok[i]["km_hiba"]), None)
    if i is None:
        return None
    teljes = kapacitas / atlag * 100
    utana = sum(s["liter"] for s in sorok[i + 1:]) / atlag * 100
    return {"km": round(max(0, min(teljes, teljes + utana - (km - sorok[i]["km"])))), "teljes": round(teljes), "id": sorok[-1]["id"]}


def szezon(ma: date) -> dict[str, str]:
    """A két lista kulcsa: melyik télre és nyárra szól, és melyik aktuális."""
    return {"tel": f"{ma.year if ma.month >= 7 else ma.year - 1}-tel", "nyar": f"{ma.year + 1 if ma.month >= 10 else ma.year}-nyar",
            "most": "tel" if ma.month >= 8 or ma.month <= 2 else "nyar"}


def szezon_szoljon(ma: date) -> str | None:
    """Szezonkezdés után egy hónapig szólhat."""
    if (10, 10) <= (ma.month, ma.day) <= (11, 10):
        return "tel"
    if (3, 20) <= (ma.month, ma.day) <= (4, 20):
        return "nyar"
    return None


def ut_havi(utak: list[dict]) -> dict[str, dict]:
    """Havi km és darab céges, magán és jelöletlen bontásban."""
    ki: dict[str, dict] = {}
    for u in utak:
        h = ki.setdefault(u["kezd"][:7], {k: {"km": 0.0, "db": 0, "ar": 0} for k in ("ceges", "magan", "nincs")})[u.get("cel") or "nincs"]
        h["km"], h["db"], h["ar"] = round(h["km"] + u["tav"], 1), h["db"] + 1, h["ar"] + (u.get("ar") or 0)
    return dict(sorted(ki.items(), reverse=True))


def _skala(k: int) -> bool:
    """A sebességmérő egybeolvadt számai, például 160 180 200."""
    s = str(k)
    for elso in (2, 3):
        x, maradek, jo = int(s[:elso]), s[elso:], 1
        if x % 10:
            continue
        while maradek:
            uj = next((x + d for d in (10, 20) if maradek.startswith(str(x + d))), None)
            if uj is None:
                break
            x, maradek, jo = uj, maradek[len(str(uj)):], jo + 1
        if not maradek and jo > 1:
            return True
    return False


def km_kepbol(sorok: list[str], legutobb: int | None) -> int | None:
    """Óraállás egy fotó szövegéből. Az előző álláshoz képest hihető értéket választja, különben nem tippel."""
    kmes, sima = set(), set()
    for s in sorok:
        s = s.replace("O", "0").replace("o", "0")
        # dátum, fordulatszám-szorzó, üzemóra, napi számláló (tizedes) és óra (12:34) kihagyása
        s = re.sub(r"\d{1,2}[./-]\d{1,2}[./-]20\d\d|20\d\d[./-]\d{1,2}[./-]\d{1,2}|[x×*]\s?10{2,3}\b|\d+\s?h\b", " ", s, flags=re.I)
        s = re.sub(r"\d+[.,]\d(?!\d)(?:\s?km)?|\d{1,2}:\d{2}", " ", s)
        for m in re.finditer(r"(?<![A-Za-z\d])(\d{1,3}(?:[ .]\d{3})+|\d{4,7})(?!\d)(\s?km\b(?!\s?/))?", s):
            reszek = m[1].split(" ")
            if len(reszek) > 1 and all(int(r) % 10 == 0 and 0 < int(r) <= 300 for r in reszek if r.isdigit()):
                continue  # két skálaszám egy sorban: „120 240”
            if not _skala(k := int(re.sub(r"\D", "", m[1]))):
                (kmes if m[2] else sima).add(k)
    if legutobb is not None:
        jo = [k for k in kmes if legutobb <= k <= legutobb + 5000]
        if jo:
            return max(jo)  # a fedélzeti számítógép úthossza sosem nagyobb az óraállásnál
        jo = [k for k in sima if legutobb <= k <= legutobb + 5000]
        return min(jo, key=lambda k: k - legutobb) if jo else None
    if jo := [k for k in kmes if 1000 <= k <= 1_500_000]:
        return max(jo)
    # „km” nélkül a négyjegyű szám inkább pontos idő vagy rádió
    jo = [k for k in sima if 10_000 <= k <= 1_500_000]
    return jo[0] if len(jo) == 1 else None


def parkolas_dij(kezd: datetime, vege: datetime, z: dict, tized: int = 0) -> float:
    """Díj a fizetős időszakba eső percekre. Helyi, időzónás idők."""
    perc, nap = 0.0, kezd.date()
    while nap <= vege.date():
        if z.get("hetvege") or nap.weekday() < 5:
            a = datetime.combine(nap, datetime.min.time(), kezd.tzinfo) + timedelta(hours=z["tol"])
            b = datetime.combine(nap, datetime.min.time(), kezd.tzinfo) + timedelta(hours=z["ig"])
            perc += max(0.0, (min(b, vege) - max(a, kezd)).total_seconds() / 60)
        nap += timedelta(days=1)
    x = round(perc * z["dij"] / 60, tized)
    return x if tized else int(x)


def parkolas_adatok(szoveg: str) -> dict:
    """Zóna, rendszám és a parkolás napja, ha a bizonylat megadja (Simple és hasonló levelek)."""
    s = _tiszta_level(szoveg)
    zona = re.search(r"Zóna:?\s*(\d{3,5})\s*(?:\(([^)]{2,60})\))?", s, re.I)
    rsz = re.search(r"Rendszám:?\s*(?:\([A-Z]{1,3}\)\s*)?([A-Z0-9][A-Z0-9 -]{3,9}?)(?=\s+[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]|\s*$)", s)
    nap = re.search(r"(?:Időtartam|Kezdete|Indítás\w*|Parkolás kezdete):?\s*(20\d\d)[.\-] ?(\d{1,2})[.\-] ?(\d{1,2})", s, re.I)
    try:
        d = date(*map(int, nap.groups())).isoformat() if nap else None
    except ValueError:
        d = None
    return {"zona": (zona[2] or zona[1]) if zona else None, "rendszam": re.sub(r"[^A-Z0-9]", "", rsz[1]) if rsz else None, "datum": d}


def parkolas_levelbol(szoveg: str) -> int | None:
    """Fizetett parkolási díj egy értesítő levélből. Csak egyértelmű összegnél ad értéket."""
    s = _tiszta_level(szoveg)
    if not re.search(r"parkol|parking", s, re.I):
        return None
    # hírlevél: „7 nap parkolás 11 042 Ft a kóddal”
    if re.search(r"kupon|kedvezmény|hírlevél|leiratkoz|akció|foglal", s, re.I) and not re.search(r"bizonylat|befejeződött", s, re.I):
        return None
    osszeg = r"(?<![\d.,])(\d{1,3}(?:[ .]\d{3})+|\d{1,6})(?:,\d{1,2})?\s*(?:,-\s*)?(?:Ft|HUF|forint)\b"
    kulcs = r"(?:végösszeg|fizetendő|összesen|fizetett|levont|terhelt|díj\w*|összeg\w*|total)"
    jo = [int(re.sub(r"\D", "", m)) for m in re.findall(kulcs + r"[^\d]{0,40}?" + osszeg, s, re.I)]
    if not jo:
        jo = [int(re.sub(r"\D", "", m)) for m in re.findall(osszeg, s, re.I)]
        if len(set(jo)) != 1:
            return None
    n = max(jo)
    return n if 0 < n <= 50000 else None


def gumi_allapot(gumi: dict, km: int | None, motor: bool = False) -> dict:
    """Szettek a felszerelés óta futott km-rel és a legkisebb profillal."""
    ki = []
    for g in gumi.get("szettek", []):
        fent = g["id"] == gumi.get("fent")
        szezon = max(0, km - gumi["fent_km"]) if fent and km is not None and gumi.get("fent_km") is not None else None
        p = [v for v in (g.get("profil") or {}).values() if v is not None]
        hatar = 2.0 if motor else 4.0 if g["evszak"] == "teli" else 3.0
        ki.append({**g, "fent": fent, "szezon_km": szezon, "km_ossz": round(g.get("km_eddig", 0) + (szezon or 0)),
                   "min_profil": min(p) if p else None, "hatar": hatar, "csere": bool(p) and min(p) < hatar})
    ki.sort(key=lambda g: not g["fent"])
    return {"szettek": ki, "fent_datum": gumi.get("fent_datum"), "fent_km": gumi.get("fent_km"), "fent_becsult": bool(gumi.get("fent_becsult"))}


class Utepito:
    """Egy folyamatban lévő út pontjai."""

    def __init__(self, kezd: float, pontok: list | None = None) -> None:
        self.kezd = kezd
        self.pontok: list[list[float]] = pontok or []

    def pont(self, ido: float, lat: float, lon: float, pontossag: float | None = None) -> bool:
        """Pont hozzáadása. False, ha kiszűrtük."""
        if pontossag is not None and pontossag > MAX_PONTOSSAG:
            return False
        if self.pontok:
            t0, la, lo = self.pontok[-1]
            d, dt = tav_m((la, lo), (lat, lon)), ido - t0
            if dt <= 0 or d < MIN_LEPES:
                return False
            if d / dt * 3.6 > MAX_SEBESSEG:
                return False
        self.pontok.append([round(ido), round(lat, 5), round(lon, 5)])
        return True

    @property
    def tav_km(self) -> float:
        p = self.pontok
        return sum(tav_m(a[1:], b[1:]) for a, b in zip(p, p[1:])) / 1000

    @property
    def hezagos(self) -> bool:
        """Túl kevés pont vagy nagy lyuk: a GPS-táv nem megbízható."""
        p = self.pontok
        return len(p) < 3 or any(tav_m(a[1:], b[1:]) / 1000 > HEZAG_KM for a, b in zip(p, p[1:]))

    @property
    def utolso(self) -> float:
        return self.pontok[-1][0] if self.pontok else self.kezd
