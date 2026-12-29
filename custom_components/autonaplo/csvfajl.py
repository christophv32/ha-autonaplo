"""Napló beolvasása más appok CSV-jéből és mentés Fuelio formátumban. Nincs benne Home Assistant."""
from __future__ import annotations

import csv
import io
import json
import re
import unicodedata
import zipfile
from datetime import date
from statistics import median

from .logika import kerek

MAX_KIBONTVA = 20 * 1024 * 1024
AR_HATAR = {"HUF": (100, 2000), "EUR": (0.4, 4), "RON": (2, 20), "RSD": (50, 500)}
MERFOLD, US_GAL, UK_GAL = 1.609344, 3.785411784, 4.54609

OSZLOP = {
    "datum": ("data", "date", "datum", "dateandtime", "datetime", "datumido", "datumesido", "idopont"),
    "liter": ("fuellitres", "fuelliters", "fuell", "liter", "liters", "litres", "litre", "volume", "volumel", "menge", "spritmenge", "mennyiseg",
              "quantity", "fuelusgallons", "fuelukgallons", "fuelgallons", "gallons", "tankoltliter", "fuelamount", "fuelkwh", "energykwh", "kwh", "toltottkwh", "fuel"),
    "osszeg": ("priceoptional", "totalcost", "totalprice", "total", "cost", "costs", "kosten", "gesamtkosten", "osszeg", "osszkoltseg", "koltseg", "vegosszeg",
               "fizetve", "amount", "value", "osszegft", "ar"),
    "price": ("price",),
    "ar": ("volumeprice", "pricel", "priceperlitre", "priceperliter", "pricelitre", "literar", "egysegar", "unitprice", "arl", "arliter"),
    "tele": ("full", "fulltank", "filledtankcompletely", "fulltankoptional", "tele", "teletank", "teletankolas", "tankart"),
    "resz": ("partial", "partialfuelup", "resztankolas"),
    "kimaradt": ("missed", "missedfuelup", "missedfillup", "kimaradt"),
    "kut": ("cityoptional", "city", "gasstation", "station", "stationname", "kut", "benzinkut", "tankstelle", "place", "location", "brand"),
    "nev": ("costtitle", "title", "typeofexpense", "typeofservice", "expensetype", "servicetype", "expense", "service", "megnevezes", "nev", "name", "description", "bemerkung"),
    "kat": ("costtypeid", "category", "kategoria", "type", "tipus", "kostenart"),
    "megj": ("notes", "notesoptional", "note", "megjegyzes", "reason"),
    "sablon": ("istemplate",), "bevetel": ("isincome",),
}
KM = re.compile(r"^(odo|kmstand|kilometerstand|tachostand|kilometerora|oraallas|km$|mileage|kmallas)")
KIHAGY = ("income", "bevetel", "reminder", "emlekezteto", "vehicle", "jarmu", "category", "categories", "kategoria", "route", "trip", "favstation", "picture", "place")
# a Fuelio beépített kategóriái, ha a fájlban nincs nevük
FUELIO_KAT = {"1": "Service", "2": "Maintenance", "4": "Registration", "5": "Parking", "6": "Wash", "7": "Tolls", "8": "Tickets", "9": "Tuning", "31": "Insurance"}
SAJAT_KAT = {"szerviz": ("1", "Szerviz"), "biztositas": ("31", "Biztosítás"), "parkolas": ("5", "Parkolás"), "egyeb": ("4", "Matrica, egyéb")}


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.replace("ß", "ss")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def _szoveg(adat: bytes) -> str:
    if adat[:4] == b"PK\x03\x04":
        try:
            with zipfile.ZipFile(io.BytesIO(adat)) as z:
                f = [i for i in z.infolist() if i.filename.lower().endswith(".csv") and not i.filename.startswith("__MACOSX")]
                if not f:
                    raise ValueError("A ZIP-ben nincs CSV fájl.")
                if len(f) > 1:
                    raise ValueError("A ZIP-ben több autó van. Bontsd ki, és ennek az autónak a CSV-jét válaszd.")
                with z.open(f[0]) as h:
                    adat = h.read(MAX_KIBONTVA + 1)
        except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as h:
            raise ValueError("Ezt a ZIP-et nem tudom kibontani.") from h
        if len(adat) > MAX_KIBONTVA:
            raise ValueError("Túl nagy fájl.")
    if adat[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return adat.decode("utf-16", "replace")
    try:
        return adat.decode("utf-8-sig")
    except UnicodeDecodeError:
        return adat.decode("cp1250", "replace")


def _reszek(szoveg: str) -> list[tuple[str, list[str], list[list[str]]]]:
    """(név, fejléc, sorok) szakaszok. A Fuelio és a Drivvo ## jellel tagolja a fájlt."""
    minta = next((s for s in szoveg.splitlines() if s.strip() and not s.strip().strip('"').startswith("##")), "")
    jel = max(";,\t", key=minta.count)
    ki, nev, fej, sorok = [], "", None, []
    for r in csv.reader(io.StringIO(szoveg, newline=""), delimiter=jel):
        if not any(c.strip() for c in r):
            continue
        if r[0].strip().startswith("##"):
            if fej:
                ki.append((nev, fej, sorok))
            nev, fej, sorok = r[0].strip("# "), None, []
        elif fej is None:
            fej = [c.strip() for c in r]
        else:
            sorok.append(r)
    if fej:
        ki.append((nev, fej, sorok))
    return ki


def _oszlopok(fej: list[str]) -> dict[str, int]:
    n, ki = [_norm(f) for f in fej], {}
    for k, nevek in OSZLOP.items():
        # a névsorrend a fontossági sorrend
        for x in nevek:
            if x in n and n.index(x) not in ki.values():
                ki[k] = n.index(x)
                break
    for i, x in enumerate(n):
        if KM.match(x):
            ki["km"] = i
            break
    return ki


def szam(s: str, ezres: bool = False) -> float | None:
    """Szám tetszőleges tizedes- és ezreselválasztóval."""
    s = re.sub(r"[^\d.,\-]", "", s or "")
    if not re.search(r"\d", s):
        return None
    if "," in s and "." in s:
        t = max(s.rfind(","), s.rfind("."))
        s = re.sub(r"[.,]", "", s[:t]) + "." + s[t + 1:]
    elif ezres and re.fullmatch(r"-?\d{1,3}([.,]\d{3})+", s) or s.count(",") > 1 or s.count(".") > 1:
        s = re.sub(r"[.,]", "", s)
    s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def _datumolvaso(ertekek: list[str]) -> tuple[callable, bool]:
    """A nap és a hónap sorrendjét az egész oszlopból dönti el."""
    p = [m.groups() for e in ertekek if (m := re.match(r"\s*(\d{1,2})[./-]\s?(\d{1,2})[./-]\s?(\d{4})", e))]
    pont = any("." in e[:6] for e in ertekek if e.strip())
    honap_elol = not pont and any(int(b) > 12 for _, b, _ in p) and not any(int(a) > 12 for a, _, _ in p)
    ketes = bool(p) and not pont and not honap_elol and not any(int(a) > 12 for a, _, _ in p)

    def olvas(s: str) -> str | None:
        try:
            if m := re.match(r"\s*(\d{4})[./-]\s?(\d{1,2})[./-]\s?(\d{1,2})", s):
                return date(*map(int, m.groups())).isoformat()
            if m := re.match(r"\s*(\d{1,2})[./-]\s?(\d{1,2})[./-]\s?(\d{4})", s):
                a, b, e = map(int, m.groups())
                return (date(e, a, b) if honap_elol else date(e, b, a)).isoformat()
        except ValueError:
            pass
        return None

    return olvas, ketes


def kategoria(s: str) -> str:
    n = _norm(s)
    for kat, szavak in (("parkolas", ("park",)), ("biztositas", ("insur", "biztosit", "versicher", "casco", "kgfb")),
                        ("szerviz", ("servi", "szerv", "mainten", "karbantart", "repair", "javit", "wartung", "reparat", "tire", "tyre", "gumi", "reifen", "oil", "olaj", "brake", "fek", "tuning", "filter", "szuro", "battery", "akku"))):
        if any(x in n for x in szavak):
            return kat
    return "egyeb"


def _igaz(s: str) -> bool:
    return _norm(s) in ("1", "10", "true", "yes", "y", "igen", "ja", "si", "sim", "tak", "full", "tele", "x")


OLAJFOLT_TANK = re.compile(r"\s*(?:Tankolás|Töltés)\s*\(\s*([\d.,]+)\s*(liter|l|kWh)\s*\)(.*)", re.I)
MARKAK = {"mol": "MOL", "omv": "OMV", "shell": "Shell", "orlen": "Orlen", "avia": "Avia", "auchan": "Auchan", "mpetrol": "M-Petrol", "mol benzinkut": "MOL", "eni": "Eni", "lukoil": "Lukoil"}


def _olajfolt_kut(megj: str) -> str:
    """„Győr - MOL · Teletank” és „MOL - Győr” ugyanaz a kút: „MOL, Győr”."""
    r = [x.strip() for x in megj.split("·") if _norm(x) not in ("", "teletank", "resztankolas")]
    if not r:
        return ""
    p = [x.strip() for x in re.split(r"\s-\s", r[0]) if x.strip() and _norm(x) != "nevtelen"]
    kulcs = lambda x: _norm(x).removesuffix("benzinkut")  # noqa: E731
    marka = next((x for x in p if kulcs(x) in MARKAK), None)
    return ", ".join([MARKAK[kulcs(marka)], *(x for x in p if x is not marka)] if marka else p)[:80]


def _olajfolt(szoveg: str, ma: str, penz, auto: str, jarmu: str | None) -> dict:
    """Az Olajfolt CSV-mentése: ---VEHICLES--- és ---SERVICES--- szakasz, a tankolás a szervizek között."""
    resz: dict[str, list[dict]] = {}
    fej, most = None, None
    for r in csv.reader(io.StringIO(szoveg, newline="")):
        if not any(c.strip() for c in r):
            continue
        if m := re.fullmatch(r"---\s*(\w+)\s*---", r[0].strip()):
            most, fej = resz.setdefault(m[1].upper(), []), None
        elif most is not None and fej is None:
            fej = [c.strip() for c in r]
        elif most is not None:
            most.append(dict(zip(fej, (c.strip() for c in r))))
    sorok = resz.get("SERVICES", [])
    autok = [{"id": v.get("id", ""), "nev": f"{v.get('make', '')} {v.get('model', '')}".strip()[:40] or "?", "db": sum(s.get("vehicleId") == v.get("id") for s in sorok)} for v in resz.get("VEHICLES", [])]
    van = [a for a in autok if a["db"]]
    if not van:
        raise ValueError("Nem találtam benne tankolást vagy költséget.")
    szavak = lambda x: {w for w in re.findall(r"\w+", x.casefold()) if len(w) > 1}  # noqa: E731
    v = next((a for a in van if a["id"] == jarmu), None) or max(van, key=lambda a: (len(szavak(a["nev"]) & szavak(auto)), a["db"]))
    tank, ktg, rossz, kwh = [], [], 0, False
    for s in sorok:
        if s.get("vehicleId") != v["id"]:
            continue
        leiras, nap = s.get("description", ""), s.get("date", "")[:10]
        if _norm(leiras).startswith("emlekeztetoalap"):
            continue  # az Olajfolt belső sora, nem elvégzett munka
        try:
            nap = date.fromisoformat(nap).isoformat()
        except ValueError:
            nap = ""
        km, ossz = szam(s.get("mileage", "")), szam(s.get("cost", "")) or szam(s.get("totalCost", "")) or 0
        km = round(km) if km and km > 0 else None
        if not nap or nap > ma or ossz < 0:
            rossz += 1
        elif m := OLAJFOLT_TANK.match(leiras):
            l = szam(m[1])
            if not l or l > 500:
                rossz += 1
                continue
            kwh = kwh or m[2].lower() == "kwh"
            tank.append({"datum": nap, "km": km, "liter": round(l, 2), "osszeg": penz(ossz), "ar": kerek(ossz / l), "kut": _olajfolt_kut(s.get("note", "")), "tele": bool(re.search(r"\btele\b", m[3], re.I))})
        elif leiras:
            n = _norm(leiras)
            kat = kategoria(leiras)
            if kat == "egyeb" and not any(x in n for x in ("matrica", "ado", "muszaki", "vizsga", "vignette", "autopalya", "mosas")):
                kat = "szerviz"
            k = {"datum": nap, "kat": kat, "nev": leiras[:80], "osszeg": penz(ossz), "km": km}
            tet = [{"nev": a, "osszeg": penz(x)} for a, b in (("Munkadíj", "laborCost"), ("Alkatrész", "partsCost"), ("Egyéb", "fixedCost")) if (x := szam(s.get(b, "")) or 0) > 0]
            if len(tet) > 1 and abs(sum(t["osszeg"] for t in tet) - k["osszeg"]) < 1:
                k["tetelek"] = tet
            ktg.append(k)
        else:
            rossz += 1
    nyers = next((x for x in resz["VEHICLES"] if x.get("id") == v["id"]), {})
    lap, egyeb = {}, []
    try:
        jell = json.loads(nyers.get("attributes") or "[]")
    except ValueError:
        jell = []
    for j in jell if isinstance(jell, list) else []:
        c, e = (str(j.get(x) or "").strip() for x in ("cimke", "ertek")) if isinstance(j, dict) else ("", "")
        n = _norm(c)
        k = next((b for a, b in (("tompitott", "tompitott"), ("tavolsagi", "tavolsagi"), ("olajmenny", "olajl"), ("olaj", "olaj"), ("akku", "akku"), ("lapat", "lapat"), ("nyomatek", "nyomatek"), ("hutofolyadek", "huto")) if a in n), None)
        if e and k and k not in lap:
            lap[k] = e[:60]
        elif c and e:
            egyeb.append(f"{c}: {e}")
    if egyeb:
        lap["megj"] = "; ".join(egyeb)[:300]
    figy = [("Kihagyott sorok hiányzó vagy hibás dátum vagy mennyiség miatt: {0}.", rossz)] if rossz else []
    if x := sum(1 for t in tank if not t["osszeg"]):
        figy.append(("Bejegyzések ár nélkül: {0}. Ezeket nullával veszem fel.", x))
    return {"forras": "Olajfolt", "kwh": kwh, "tankolas": tank, "koltseg": ktg, "figyelmeztetes": figy, "autok": van, "jarmu": v["id"], "adatlap": lap}


def beolvas(adat: bytes, ma: str, penznem: str = "HUF", auto: str = "", jarmu: str | None = None) -> dict:
    """Bejegyzések és figyelmeztetések. Amit nem ért biztosan, kihagyja és megszámolja."""
    penz = lambda x: round(x) if penznem == "HUF" else round(x, 2)  # noqa: E731
    szoveg = _szoveg(adat)
    if re.search(r'^"?---\s*VEHICLES\s*---', szoveg[:2000], re.M) and re.search(r'^"?---\s*SERVICES\s*---', szoveg, re.M):
        return _olajfolt(szoveg, ma, penz, auto, jarmu)
    reszek = _reszek(szoveg)
    nevek = [_norm(r[0]) for r in reszek]
    forras = "Fuelio" if "log" in nevek else "Drivvo" if any(x.startswith("refuel") for x in nevek) else "Spritmonitor" if any("tankart" in map(_norm, r[1]) for r in reszek) else "CSV"
    kat_nev = dict(FUELIO_KAT)
    for (_, fej, sorok), n in zip(reszek, nevek):
        if "categor" in n:
            f = [_norm(x) for x in fej]
            if "costtypeid" in f and "name" in f:
                kat_nev |= {r[f.index("costtypeid")].strip(): r[f.index("name")].strip() for r in sorok if len(r) > max(f.index("costtypeid"), f.index("name"))}
    tank, ktg, figy, rossz, km_szorzo, van_liter, kwh = [], [], [], 0, 1.0, False, False
    for (_, fej, sorok), n in zip(reszek, nevek):
        o = _oszlopok(fej)
        if any(k in n for k in KIHAGY) or "datum" not in o:
            continue
        v = lambda r, k: r[o[k]].strip() if k in o and o[k] < len(r) else ""  # noqa: E731,B023
        olvas, ketes = _datumolvaso([v(r, "datum") for r in sorok])
        if ketes and not any("sorrendben" in f[0] for f in figy):
            figy.append(("Nem egyértelmű a dátum, nap/hónap/év sorrendben olvastam. Nézd meg a dátumokat.",))
        kf = _norm(fej[o["km"]]) if "km" in o else ""
        if kf.endswith(("mi", "miles", "mile", "mileage")) and kf != "kmi":
            km_szorzo = MERFOLD
        km = lambda r: None if not (x := szam(v(r, "km"), True)) or x < 0 else round(x * km_szorzo)  # noqa: E731,B023
        if "liter" in o:
            van_liter = True
            lf = _norm(fej[o["liter"]])
            kwh = kwh or "kwh" in lf
            szorzo = (UK_GAL if "uk" in lf or "imp" in lf else US_GAL) if "gal" in lf else 1.0
            # a puszta „price” lehet literár és végösszeg is: a nagyságrend dönt
            if "price" in o and "osszeg" not in o and "ar" not in o:
                a = [(x, l) for r in sorok if (x := szam(v(r, "price"), True)) and (l := szam(v(r, "liter")))]
                o["ar" if a and median(x for x, _ in a) < 1500 and median(x / l for x, l in a) < 100 else "osszeg"] = o["price"]
            tankart = "tele" in o and _norm(fej[o["tele"]]) == "tankart"
            for r in sorok:
                d, l = olvas(v(r, "datum")), szam(v(r, "liter"))
                # vegyes napló: liter nélküli, de megnevezett és árazott sor szerviz vagy más költség
                if d and d <= ma and not l and (nev := v(r, "nev") or v(r, "kat")) and (x := szam(v(r, "osszeg"), True)) and x > 0:
                    ktg.append({"datum": d, "kat": kategoria(f"{v(r, 'kat')} {nev}"), "nev": nev[:80], "osszeg": penz(x), "km": km(r)})
                    continue
                if not d or d > ma or not l or not 0 < l * szorzo <= 500:
                    rossz += 1
                    continue
                l *= szorzo
                ossz, ar = szam(v(r, "osszeg"), True), szam(v(r, "ar"))
                ossz = ossz if ossz else (ar or 0) * l / szorzo
                t = v(r, "tele")
                tele = (t != "2") if tankart else _igaz(t) if "tele" in o else not _igaz(v(r, "resz")) if "resz" in o else True
                e = {"datum": d, "km": km(r), "liter": round(l, 2), "osszeg": penz(ossz), "ar": kerek(ossz / l), "kut": v(r, "kut")[:80], "tele": tele}
                if (tankart and t == "0") or _igaz(v(r, "kimaradt")):
                    e["kimaradt"] = True
                tank.append(e)
        elif "osszeg" in o:
            for r in sorok:
                if v(r, "sablon") == "1" or v(r, "bevetel") == "1":
                    continue
                d, ossz = olvas(v(r, "datum")), szam(v(r, "osszeg"), True)
                if not d or d > ma or ossz is None or ossz < 0:
                    rossz += 1
                    continue
                k = v(r, "kat")
                k = kat_nev.get(k, k)
                nev = v(r, "nev") or v(r, "megj") or k or "Költség"
                sajat = {x[1]: a for a, x in SAJAT_KAT.items()}
                besorol = sajat.get(k) or kategoria(k)
                if besorol == "egyeb" and k not in sajat:
                    besorol = kategoria(nev if k else f"{nev} {n}")
                ktg.append({"datum": d, "kat": besorol, "nev": nev[:80], "osszeg": penz(ossz), "km": km(r)})
    if not tank and not ktg:
        raise ValueError("Nem találtam benne tankolást vagy költséget." if reszek else "Üres vagy olvashatatlan fájl.")
    if km_szorzo != 1:
        figy.append(("A mérföldet kilométerre váltottam.",))
    if rossz:
        figy.append(("Kihagyott sorok hiányzó vagy hibás dátum vagy mennyiség miatt: {0}.", rossz))
    if x := sum(1 for t in tank if not t["osszeg"]):
        figy.append(("Bejegyzések ár nélkül: {0}. Ezeket nullával veszem fel.", x))
    if not kwh and (a := [t["ar"] for t in tank if t["ar"]]) and penznem in AR_HATAR and not AR_HATAR[penznem][0] <= median(a) <= AR_HATAR[penznem][1]:
        figy.append(("Az átlagos egységár {0}, ez nem a te pénznemednek tűnik. Az összegeket átváltás nélkül veszem át.", str(round(median(a), 2)).replace(".", ",")))
    if van_liter and not any(t["km"] for t in tank):
        figy.append(("Nincs kilométeróra-adat, ezért fogyasztást nem tudok számolni.",))
    return {"forras": forras, "kwh": kwh, "tankolas": tank, "koltseg": ktg, "figyelmeztetes": figy}


def kulcs(fajta: str, x: dict) -> tuple:
    """Két bejegyzés ugyanaz-e: ismételt importnál ne duplázódjon."""
    if fajta == "tankolas":
        return x["datum"], round(x["liter"], 1), x.get("km") or x["osszeg"]
    return x["datum"], x["osszeg"], x["nev"].casefold()


def fuelio(auto: dict, tankolas: list[dict], koltseg: list[dict], kwh: bool = False) -> str:
    """Fuelio szerkezetű CSV."""
    ki = io.StringIO()
    w = csv.writer(ki, quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writerows([["## Vehicle"], ["Name", "Description", "DistUnit", "FuelUnit", "ConsumptionUnit", "ImportCSVDateFormat", "VIN", "Insurance", "Plate", "Make", "Model", "Year"],
                 [auto["nev"], "", 0, 0, 0, "yyyy-MM-dd", "", "", auto.get("rendszam", ""), "", "", ""], ["## Log"],
                 ["Data", "Odo (km)", "Fuel (kWh)" if kwh else "Fuel (litres)", "Full", "Price (optional)", "l/100km (optional)", "latitude (optional)", "longitude (optional)", "City (optional)", "Notes (optional)", "Missed"]])
    for t in tankolas:
        w.writerow([t["datum"], t["km"] if t.get("km") is not None else "", t["liter"], int(t.get("tele", True)), t["osszeg"], t.get("fogyasztas") or "", "", "", t.get("kut", ""), "", int(bool(t.get("kimaradt")))])
    w.writerows([["## CostCategories"], ["CostTypeID", "Name", "priority", "color"], *([a, b, 0, ""] for a, b in SAJAT_KAT.values()), ["## Costs"],
                 ["CostTitle", "Date", "Odo", "CostTypeID", "Notes", "Cost", "flag", "idR", "read", "RemindOdo", "RemindDate", "isTemplate", "RepeatOdo", "RepeatMonths", "isIncome", "UniqueId"]])
    for i, k in enumerate(koltseg, 1):
        w.writerow([k["nev"], k["datum"], k["km"] if k.get("km") is not None else 0, SAJAT_KAT[k["kat"]][0], ", ".join(t["nev"] for t in k.get("tetelek", [])), k["osszeg"], 0, 0, 1, 0, "", 0, 0, 0, 0, i])
    return ki.getvalue()


def utnaplo(utak: list[dict], sz) -> str:
    """Úti lista magyar Excelhez: pontosvessző, tizedesvessző, BOM."""
    def t(s) -> str:
        s = str(s or "")
        return "'" + s if s[:1] in "=+-@\t\r" and s else s

    ki = io.StringIO()
    w = csv.writer(ki, delimiter=";", lineterminator="\r\n")
    w.writerow([*(sz(x) for x in ("Dátum", "Indulás", "Érkezés", "Honnan", "Hova", "Jelölés", "Megjegyzés")), "Km", f"{sz('Üzemanyag')}, {sz.jel}"])
    jel = {"ceges": sz("Céges"), "magan": sz("Magán")}
    for u in utak:
        w.writerow([u["kezd"][:10], u["kezd"][11:16], u["vege"][11:16] if u["perc"] else "", t(u.get("honnan")), t(u.get("hova")), jel.get(u.get("cel"), ""), t(u.get("megj")), f"{u['tav']:.1f}".replace(".", ","), str(u.get("ar") or "").replace(".", ",")])
    w.writerow([sz("Összesen"), "", "", "", "", "", "", f"{sum(u['tav'] for u in utak):.1f}".replace(".", ","), round(sum(u.get("ar") or 0 for u in utak), 2)])
    return "\ufeff" + ki.getvalue()
