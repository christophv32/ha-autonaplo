"""Egy autó adatai, emlékeztetői és útjai."""
from __future__ import annotations

import logging
import re
from base64 import b64decode
import shutil
from math import isfinite
from datetime import date, datetime, timedelta
from typing import Any
from uuid import uuid4

from homeassistant.const import ATTR_LATITUDE, ATTR_LONGITUDE
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change, async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import csvfajl
from . import logika as L
from .kepek import AZON, mappa, pdf_szoveg
from .nyelv import NYELVEK, Hiba, Szotar, betolt
from .const import CONF_AR, CONF_KM, CONF_MOBIL, CONF_TOLTO, ERTESITESEK, HAJTASOK, CONF_ERTESITES, CONF_KOVETO, CONF_NEV, CONF_PONTOK_NAP, CONF_RENDSZAM, CONF_WAZE_REGIO, DOMAIN, IRATOK, JEL, KATEGORIAK, ADATLAP, KEREKEK, MOTOROK, SZEZON, SZEZON_MOTOR, TIPUSOK, UTCEL, CONF_JARMU, JARMUVEK

_LOG = logging.getLogger(__name__)
LISTAK = ("tankolas", "toltes", "koltseg", "emlekezteto", "oraallas", "utak")
AUTO_VEGE = 20 * 60  # mp mozgás nélkül: elfelejtett leállítás
MIN_UT_KM = 0.3


def _szam(v: Any, nev: str, also: float = 0, felso: float = 1e8, kell: bool = True) -> float | None:
    if v in (None, ""):
        if kell:
            raise Hiba("Hiányzik: {0}.", nev)
        return None
    try:
        x = float(v)
    except (TypeError, ValueError) as h:
        raise Hiba("Nem szám: {0}.", nev) from h
    if not also <= x <= felso:
        raise Hiba("Hibás érték: {0}.", nev)
    return x


def _egesz(v: Any, nev: str, felso: float = 3_000_000) -> int | None:
    x = _szam(v, nev, 0, felso, False)
    return None if x is None else round(x)


def _datum(v: Any, kell: bool = True) -> str | None:
    if not v:
        if kell:
            return dt_util.now().date().isoformat()
        return None
    try:
        return date.fromisoformat(str(v)[:10]).isoformat()
    except ValueError as h:
        raise Hiba("Hibás dátum.") from h


def _szoveg(v: Any, hossz: int = 80) -> str:
    return str(v or "").strip()[:hossz]


class Naplo:
    """Tárolás és üzleti logika."""

    def __init__(self, hass: HomeAssistant, entry) -> None:
        self.hass, self.entry = hass, entry
        self._tar: Store[dict] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self._pont_tar: Store[dict] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.pontok")
        self.adat: dict[str, Any] = {}
        self.pontok: dict[str, list] = {}
        self.ut: L.Utepito | None = None
        self._le: list = []
        self.t = Szotar({}, "hu", hass.config.currency)

    # ---- alap ----
    @property
    def opcio(self) -> dict:
        return {**self.entry.data, **self.entry.options}

    @property
    def auto(self) -> dict:
        return {"nev": self.opcio[CONF_NEV], "rendszam": self.opcio.get(CONF_RENDSZAM, ""), **self.adat.get("auto", {})}

    async def betolt(self) -> None:
        self.adat = await self._tar.async_load() or {}
        self.adat.setdefault("auto", {"tipus": "hatch", "szin": "#1d4f9c"})
        if self.adat["auto"].get("jarmu") not in JARMUVEK:
            self.adat["auto"]["jarmu"] = "motor" if self.entry.data.get(CONF_JARMU) == "motor" else "auto"
            if self.motor:
                self.adat["auto"]["tipus"] = "motor"
        if self.adat["auto"].get("tipus") not in TIPUSOK:
            # kézzel módosított napló ismeretlen típussal: a szerkesztő oldal is megnyíljon
            self.adat["auto"]["tipus"] = "motor" if self.motor else "hatch"
        if "nyelv" not in self.adat["auto"]:
            # új autó a többi nyelvén indul
            self.adat["auto"]["nyelv"] = next((n.adat["auto"].get("nyelv") for n in self._mind() if n is not self), None)
        await self._szotar()
        for k in LISTAK:
            self.adat.setdefault(k, [])
        self.adat.setdefault("gumi", {"szettek": [], "fent": None})
        self.adat.setdefault("parkolas", None)
        self.adat.setdefault("pzonak", [])
        self.adat.setdefault("levelek", [])
        self.adat.setdefault("irat", [])
        self.adat.setdefault("lista", {"kesz": {}, "sajat": [], "szolt": None})
        self.adat.setdefault("import", None)
        self.pontok = await self._pont_tar.async_load() or {}
        await self.hass.async_add_executor_job(self._arva_kepek)
        if f := self.adat.get("folyamatban"):
            self.ut = L.Utepito(f["kezd"], f["pontok"])

    @property
    def motor(self) -> bool:
        return self.adat["auto"].get("jarmu") == "motor"

    def _mind(self) -> list[Naplo]:
        return [e.runtime_data for e in self.hass.config_entries.async_loaded_entries(DOMAIN)]

    async def _szotar(self) -> None:
        """A kártyán választott nyelv, különben a Home Assistant nyelve."""
        ny = self.adat["auto"].get("nyelv") or self.hass.config.language
        self.t = Szotar(await self.hass.async_add_executor_job(betolt, ny), ny, self.hass.config.currency)

    def _arva_kepek(self) -> None:
        """Feltöltött, de el nem mentett vagy törölt bejegyzéshez tartozó fotók eltakarítása."""
        m = mappa(self.hass, self.entry.entry_id)
        kell = {x["kep"] for k in ("tankolas", "toltes", "koltseg") for x in self.adat[k] if x.get("kep")} | {k for i in self.adat["irat"] for k in i["kepek"]} | {self.adat["auto"].get("kep")}
        if m.is_dir():
            for f in m.glob("*.jpg"):
                if f.stem not in kell:
                    f.unlink(missing_ok=True)

    def indit(self) -> None:
        if koveto := self.opcio.get(CONF_KOVETO):
            self._le.append(async_track_state_change_event(self.hass, [koveto], self._mozgas))
        if tolto := self.opcio.get(CONF_TOLTO):
            self._le.append(async_track_state_change_event(self.hass, [tolto], self._toltes_mero))
        if km := self.opcio.get(CONF_KM):
            self._le.append(async_track_state_change_event(self.hass, [km], callback(lambda _e: self.valtozott())))
        if mobil := self.opcio.get(CONF_MOBIL):
            self._le.append(async_track_state_change_event(self.hass, [mobil], self._mobil))
        self._le.append(self.hass.bus.async_listen("imap_content", self._level))
        self._le.append(async_track_time_change(self.hass, self._reggel, hour=9, minute=0, second=0))
        self._le.append(async_track_time_interval(self.hass, self._ut_or, timedelta(minutes=2)))

    async def leallit(self) -> None:
        while self._le:
            self._le.pop()()
        await self._tar.async_save(self.adat)

    async def torol_mindent(self) -> None:
        await self._tar.async_remove()
        await self._pont_tar.async_remove()
        m = mappa(self.hass, self.entry.entry_id)
        await self.hass.async_add_executor_job(shutil.rmtree, m, True)

    @callback
    def valtozott(self) -> None:
        self._tar.async_delay_save(lambda: self.adat, 1)
        async_dispatcher_send(self.hass, JEL.format(self.entry.entry_id))

    # ---- összesítés ----
    def osszes(self) -> dict:
        """Minden, amire a kártyának és a szenzoroknak szüksége van."""
        ma = dt_util.now().date()
        hajtas = self.adat["auto"].get("hajtas", "uzemanyag")
        tank, tolt = L.fogyasztas(self.adat["tankolas"]), L.fogyasztas(self.adat["toltes"], True)
        f = tolt if hajtas == "elektromos" else tank
        km, kmd = L.utolso_km(self.adat)
        bkm = self.becsult_km()
        if (szk := self._km_szenzor()) is not None and szk == bkm:
            km, kmd = szk, ma.isoformat()
        nezet = lambda x: {"sorok": x["sorok"][::-1], "atlag": x["atlag"], "ft_km": x["ft_km"], "utolso": x["sorok"][-1] if x["sorok"] else None, "megugrott": L.megugrott(x["sorok"])}  # noqa: E731
        eml = [L.emlekezteto_allapot(e, ma, bkm) for e in self.adat["emlekezteto"]]
        eml.sort(key=lambda e: e["arany"])
        utolso = f["sorok"][-1] if f["sorok"] else None
        return {
            "id": self.entry.entry_id, "auto": self.auto, "ma": ma.isoformat(),
            "hajtas": hajtas, "tank": nezet(tank), "tolt": nezet(tolt), "penznem": self.t.penznem,
            "km_ar": L.kozos_km_ar(self.adat["tankolas"], self.adat["toltes"]) if hajtas == "hibrid" else f["ft_km"],
            "hatotav": None if hajtas == "elektromos" else L.hatotav(tank["sorok"], tank["atlag"], self.adat["auto"].get("tartaly"), bkm),
            "ertesit": {k: self._kell(k) for k in ERTESITESEK}, "van_ertesito": bool(self.opcio.get(CONF_ERTESITES)),
            "km": km, "km_datum": kmd, "becsult_km": bkm, "atlag": f["atlag"], "ft_km": f["ft_km"],
            "utolso": utolso, "tankolas": f["sorok"][::-1],
            "koltseg": sorted(self.adat["koltseg"], key=lambda k: k["datum"], reverse=True),
            "emlekezteto": eml, "havi": L.havi_koltseg(self.adat),
            "utak": [u for u in reversed(self.adat["utak"])][:200],
            "folyamatban": None if self.ut is None else {"kezd": self.ut.kezd, "tav": round(self.ut.tav_km, 1), "pontok": len(self.ut.pontok)},
            "koveto": bool(self.opcio.get(CONF_KOVETO)), "gumi": L.gumi_allapot(self.adat["gumi"], bkm, self.motor), "parkolas": self.adat["parkolas"],
            "celok": self._celok(), "pzonak": self.adat["pzonak"],
            "irat": sorted((L.emlekezteto_allapot(i, ma, None) for i in self.adat["irat"]), key=lambda i: i["datum"] or "9999"),
            "lista": self._lista(ma), "ut_havi": L.ut_havi(self.adat["utak"]), "import": self.adat["import"],
        }

    # ---- km-óra és töltő szenzorból ----
    def _ertek(self, azon: str | None) -> float | None:
        st = self.hass.states.get(azon) if azon else None
        try:
            v = float(st.state) if st else None
        except ValueError:
            return None
        return v if v is not None and isfinite(v) else None

    def _km_szenzor(self) -> int | None:
        azon = self.opcio.get(CONF_KM)
        if (v := self._ertek(azon)) is None or v <= 0:
            return None
        e = self.hass.states.get(azon).attributes.get("unit_of_measurement")
        return round(v * csvfajl.MERFOLD if e == "mi" else v / 1000 if e == "m" else v)

    def becsult_km(self) -> int | None:
        """Az autó saját km-órája, ha van róla szenzor, különben az utakból becsült állás."""
        b, sz = L.becsult_km(self.adat), self._km_szenzor()
        rogz = L.utolso_km(self.adat)[0]
        return sz if sz is not None and (rogz is None or sz >= rogz) else b

    @callback
    def _toltes_mero(self, ev: Event[EventStateChangedData]) -> None:
        """A töltő összesített kWh-számlálója. A növekedés egy töltés."""
        azon = self.opcio[CONF_TOLTO]
        if (v := self._ertek(azon)) is None:
            return
        if self.hass.states.get(azon).attributes.get("unit_of_measurement") == "Wh":
            v /= 1000
        m = self.adat.get("tolto")
        if m is None or v < m["utolso"] - 0.01:
            # első érték vagy nullázott számláló: innen mérünk
            self.adat["tolto"] = {"alap": v, "utolso": v, "ido": 0}
        elif v > m["utolso"]:
            m.update(utolso=v, ido=dt_util.utcnow().timestamp())
        else:
            return
        self._tar.async_delay_save(lambda: self.adat, 5)

    async def _toltes_or(self) -> None:
        """45 perc növekedés nélkül: vége a töltésnek, bekerül a naplóba."""
        m = self.adat.get("tolto")
        if not m or not m["ido"] or dt_util.utcnow().timestamp() - m["ido"] < 45 * 60:
            return
        kwh, m["alap"], m["ido"] = round(m["utolso"] - m["alap"], 2), m["utolso"], 0
        if kwh < 0.5:
            self.valtozott()
            return
        await self.ment("toltes", {"liter": kwh, "km": self.becsult_km(), "kut": self.t("Otthon"), "tele": True})
        await self._ertesit(self.t("Töltés rögzítve: {0} kWh, {1}.", self.t.szam(kwh, 1), self.t.penz(self.adat["toltes"][-1]["osszeg"])))

    def _penz(self, x: float) -> float:
        return round(x) if not self.t.tized else round(x, 2)

    def _ut_ar(self, tav: float) -> float | None:
        """Egy út energiaköltsége az átlagfogyasztás és az utolsó egységár alapján."""
        h = self.adat["auto"].get("hajtas", "uzemanyag")
        if h == "hibrid":
            a = L.kozos_km_ar(self.adat["tankolas"], self.adat["toltes"])
            return self._penz(tav * a) if a else None
        f = L.fogyasztas(self.adat["toltes" if h == "elektromos" else "tankolas"], h == "elektromos")
        ar = next((x["ar"] for x in reversed(f["sorok"]) if x["ar"]), None)
        return self._penz(tav * f["atlag"] / 100 * ar) if f["atlag"] and ar else None

    # ---- mentés, törlés ----
    async def ment(self, fajta: str, d: dict) -> dict:
        """Ellenőriz, majd új bejegyzést ment vagy meglévőt módosít."""
        figy = None
        if fajta == "auto":
            if d.get("tipus") in TIPUSOK:
                self.adat["auto"]["tipus"] = d["tipus"]
            if d.get("jarmu") in JARMUVEK:
                self.adat["auto"]["jarmu"] = d["jarmu"]
            if d.get("hajtas") in HAJTASOK:
                self.adat["auto"]["hajtas"] = d["hajtas"]
            if self.motor != (self.adat["auto"]["tipus"] in MOTOROK):
                self.adat["auto"]["tipus"] = "motor" if self.motor else "hatch"
            if self.motor and self.adat["auto"].get("hajtas") == "hibrid":
                self.adat["auto"]["hajtas"] = "uzemanyag"
            for k, nev, felso in (("tartaly", "tank mérete", 500), ("otthoni_ar", "otthoni áramár", 10000)):
                if k in d:
                    self.adat["auto"][k] = _szam(d[k], nev, 0, felso, False)
            if isinstance(d.get("ertesit"), dict):
                self.adat["auto"]["ertesit"] = {k: bool(d["ertesit"].get(k, self._kell(k))) for k in ERTESITESEK}
            for k, nev in (("vetelar", "vételár"), ("mai_ertek", "mai érték")):
                if k in d:
                    self.adat["auto"][k] = _szam(d[k], nev, 0, 1e9, False)
            if "terites" in d:
                self.adat["auto"]["terites"] = _szam(d["terites"], "térítés", 0, 1000, False)
            if "nav_ut" in d:
                self.adat["auto"]["nav_ut"] = bool(d["nav_ut"])
            if "kep" in d:
                uj, regi = str(d["kep"] or ""), self.adat["auto"].get("kep")
                if uj and not AZON.match(uj):
                    raise Hiba("Ezt a képet nem tudom megnyitni.")
                self.adat["auto"]["kep"] = uj or None
                if regi and regi != uj:
                    await self.hass.async_add_executor_job(lambda: (mappa(self.hass, self.entry.entry_id) / f"{regi}.jpg").unlink(missing_ok=True))
            szin = str(d.get("szin", ""))
            if len(szin) == 7 and szin[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in szin[1:]):
                self.adat["auto"]["szin"] = szin.lower()
            self.valtozott()
            return {"figyelmeztetes": None}
        if fajta == "nyelv":
            ny = d.get("nyelv") if d.get("nyelv") in ("hu", *NYELVEK) else None
            for n in {id(x): x for x in (self, *self._mind())}.values():
                n.adat["auto"]["nyelv"] = ny
                await n._szotar()
                n.valtozott()
            return {"figyelmeztetes": None}
        if fajta == "adatlap":
            self.adat["auto"]["adatlap"] = {k: x for k in ADATLAP if (x := _szoveg(d.get(k), 300 if k == "megj" else 60))}
            self.valtozott()
            return {"figyelmeztetes": None}
        if fajta == "toltesek":
            self._toltesek([t for t in d.get("lista") or [] if isinstance(t, dict)])
            return {"figyelmeztetes": None}
        if fajta in ("pzona", "irat", "ut", "lista"):
            {"pzona": self._pzona_ment, "irat": self._irat_ment, "ut": self._ut_ment_adat, "lista": self._lista_ment}[fajta](d)
            return {"figyelmeztetes": None}
        if fajta == "gumi":
            await self._gumi_ment(d)
            return {"figyelmeztetes": None}
        if fajta in ("tankolas", "toltes"):
            liter = _szam(d.get("liter"), "kWh" if fajta == "toltes" else "liter", 0.1, 500)
            if fajta == "toltes" and d.get("osszeg") in (None, ""):
                ossz = liter * (self.adat["auto"].get("otthoni_ar") or 0)
            else:
                # régi, füzetből felvitt tankolásnál nem mindig van ár
                ossz = _szam(d.get("osszeg"), "összeg", 0, 1e7, False) or 0
            if d.get("km") in (None, "") and not d.get("id") and _datum(d.get("datum")) == _datum(None):
                d = {**d, "km": self._km_szenzor()}
            uj = {"datum": _datum(d.get("datum")), "km": _egesz(d.get("km"), "km"), "liter": round(liter, 2),
                  "osszeg": self._penz(ossz), "ar": L.kerek(ossz / liter), "kut": _szoveg(d.get("kut")), "tele": bool(d.get("tele", True))}
            if d.get("kimaradt"):
                uj["kimaradt"] = True
            if fajta == "tankolas":
                regi = next((t for t in self.adat["tankolas"] if t["id"] == d.get("id")), None)
                piac = regi.get("piac") if regi else self._ertek(self.opcio.get(CONF_AR)) if uj["datum"] == _datum(None) else None
                # csak akkor hasonlítjuk, ha a szenzor valóban ilyen üzemanyag ára lehet
                if piac and uj["ar"] and 0.6 < uj["ar"] / piac < 1.6:
                    uj["piac"] = L.kerek(piac)
            tobbi = [t for k in ("tankolas", "toltes") for t in self.adat[k] if t["id"] != d.get("id")]
            if figy := L.km_figyelmeztetes(uj["km"], tobbi, uj["datum"]):
                figy = self.t(*figy)
        elif fajta == "koltseg":
            if d.get("kat") not in KATEGORIAK:
                raise Hiba("Ismeretlen kategória.")
            tet = [{"nev": n, "osszeg": self._penz(_szam(t.get("osszeg"), "összeg", 0, 1e8, False) or 0)} for t in (d.get("tetelek") or [])[:40] if isinstance(t, dict) and (n := _szoveg(t.get("nev")))]
            ossz = _szam(d.get("osszeg"), "összeg", 0, 1e8, not tet)
            uj = {"datum": _datum(d.get("datum")), "kat": d["kat"], "nev": _szoveg(d.get("nev")) or _szoveg(", ".join(t["nev"] for t in tet)) or "Költség",
                  "osszeg": self._penz(sum(t["osszeg"] for t in tet) if ossz is None else ossz), "km": _egesz(d.get("km"), "km")}
            if tet:
                uj["tetelek"] = tet
        elif fajta == "emlekezteto":
            uj = {"nev": _szoveg(d.get("nev")), "datum": _datum(d.get("datum"), False), "km": _egesz(d.get("km"), "km"),
                  "ismet_ho": _egesz(d.get("ismet_ho"), "ismétlés", 240) or None, "ismet_km": _egesz(d.get("ismet_km"), "ismétlés") or None,
                  "kat": d.get("kat") if d.get("kat") in KATEGORIAK else "szerviz"}
            if not uj["nev"]:
                raise Hiba("Adj nevet a teendőnek.")
            if uj["datum"] is None and uj["km"] is None:
                raise Hiba("Adj meg dátumot vagy kilométert.")
        elif fajta == "oraallas":
            uj = {"datum": _datum(d.get("datum")), "km": _egesz(d.get("km"), "km")}
            if uj["km"] is None:
                raise Hiba("Hiányzik: km.")
        else:
            raise Hiba("Ismeretlen típus.")
        if fajta in ("tankolas", "toltes", "koltseg") and AZON.match(str(d.get("kep") or "")):
            uj["kep"] = d["kep"]
        lista = self.adat[fajta]
        if d.get("id"):
            i = next((i for i, x in enumerate(lista) if x["id"] == d["id"]), None)
            if i is None:
                raise Hiba("Ez a bejegyzés már nincs meg.")
            lista[i] = {"id": d["id"], **uj}
        else:
            lista.append({"id": uuid4().hex[:12], **uj})
            if fajta == "koltseg":
                # egy szervizben több teendő is elkészülhet
                for azon in {str(x) for x in d.get("kesz") or []}:
                    self._leptet(azon, uj["datum"], uj["km"])
                # gumicsere a szerviznaplóból: a szett is felkerül
                if any(x["id"] == d.get("szett") for x in self.adat["gumi"]["szettek"]):
                    self._felszerel(d["szett"], uj["datum"], uj["km"])
        self.valtozott()
        return {"figyelmeztetes": figy}

    async def torol(self, fajta: str, azon: str) -> None:
        if fajta == "gumi":
            g = self.adat["gumi"]
            g["szettek"] = [x for x in g["szettek"] if x["id"] != azon]
            if g.get("fent") == azon:
                g["fent"] = None
            self.valtozott()
            return
        if fajta == "irat":
            self.adat["irat"] = [x for x in self.adat["irat"] if x["id"] != azon]
            self.valtozott()
            return
        if fajta == "lista":
            self.adat["lista"]["sajat"] = [x for x in self.adat["lista"]["sajat"] if x["id"] != azon]
            self.valtozott()
            return
        if fajta == "import":
            if i := self.adat["import"]:
                for k in ("tankolas", "toltes", "koltseg"):
                    self.adat[k] = [x for x in self.adat[k] if x.get("import") != i["id"]]
                a = self.adat["auto"].get("adatlap", {})
                for k, v in i.get("adatlap", {}).items():
                    if a.get(k) == v:
                        a.pop(k)
            self.adat["import"] = None
            self.valtozott()
            return
        if fajta == "pzona":
            self.adat["pzonak"] = [z for z in self.adat["pzonak"] if z["id"] != azon]
            self.valtozott()
            return
        if fajta == "parkolas":
            self.adat["parkolas"] = None
            self.valtozott()
            return
        if fajta not in LISTAK:
            raise Hiba("Ismeretlen típus.")
        self.adat[fajta] = [x for x in self.adat[fajta] if x["id"] != azon]
        if fajta == "utak" and self.pontok.pop(azon, None) is not None:
            await self._pont_tar.async_save(self.pontok)
        self.valtozott()

    # ---- import ----
    def importal(self, be: dict, ment: bool) -> dict:
        """Előnézet, vagy tényleges felvétel. A már meglévő bejegyzéseket kihagyja."""
        azon, uj, volt = uuid4().hex[:12], {}, 0
        h = self.adat["auto"].get("hajtas", "uzemanyag")
        # villanyautónál, vagy ha a fájl kWh-t ír, ezek töltések
        en = "toltes" if h == "elektromos" or (h == "hibrid" and be.get("kwh")) else "tankolas"
        for k, honnan in ((en, "tankolas"), ("koltseg", "koltseg")):
            van = {csvfajl.kulcs(honnan, x) for x in self.adat[k]}
            uj[k] = [x for x in be[honnan] if csvfajl.kulcs(honnan, x) not in van]
            volt += len(be[honnan]) - len(uj[k])
        egyutt = L.fogyasztas([*self.adat[en], *uj[en]], en == "toltes")
        nap = sorted(x["datum"] for k in uj for x in uj[k])
        figy = [self.t(*f) for f in be["figyelmeztetes"]]
        if x := sum(1 for s in egyutt["sorok"] if s["km_hiba"]):
            figy.append(self.t("Bejegyzések, ahol a km kevesebb az előzőnél: {0}. Ezek nem számítanak a fogyasztásba, a listában pirosak lesznek.", x))
        ki = {"forras": be["forras"], "tankolas": len(uj[en]), "kwh": en == "toltes", "koltseg": len(uj["koltseg"]), "volt": volt, "tol": nap[0] if nap else None, "ig": nap[-1] if nap else None,
              "ft": sum(x["osszeg"] for k in uj for x in uj[k]), "atlag": egyutt["atlag"], "figyelmeztetes": figy, "autok": be.get("autok", []), "jarmu": be.get("jarmu"), "minta": sorted(uj[en], key=lambda x: x["datum"])[-3:][::-1]}
        lap = {k: v for k, v in be.get("adatlap", {}).items() if k in ADATLAP and not self.adat["auto"].get("adatlap", {}).get(k)}
        ki["adatlap"] = len(lap)
        if ment and nap:
            self.adat["auto"]["adatlap"] = {**self.adat["auto"].get("adatlap", {}), **lap}
            for k in uj:
                self.adat[k].extend({"id": uuid4().hex[:12], "import": azon, **x} for x in uj[k])
            self.adat["import"] = {"id": azon, "forras": be["forras"], "db": ki["tankolas"] + ki["koltseg"], "mikor": dt_util.now().date().isoformat(), "adatlap": lap}
            self.valtozott()
        return ki

    # ---- iratok, szezonális lista, útcél ----
    def _irat_ment(self, d: dict) -> None:
        nev = _szoveg(d.get("nev"), 60)
        if not nev:
            raise Hiba("Adj nevet az iratnak.")
        kepek = [k for k in str(d.get("kepek") or "").split(",") if AZON.match(k)][:8]
        uj = {"nev": nev, "fajta": d.get("fajta") if d.get("fajta") in IRATOK else "egyeb", "szam": _szoveg(d.get("szam"), 40), "megj": _szoveg(d.get("megj"), 200),
              "datum": _datum(d.get("datum"), False), "kepek": kepek}
        regi = next((x for x in self.adat["irat"] if x["id"] == d.get("id")), None)
        if d.get("id") and regi is None:
            raise Hiba("Ez az irat már nincs meg.")
        if regi:
            if regi["datum"] != uj["datum"]:
                regi.pop("szolt", None)
            regi.update(uj)
        else:
            self.adat["irat"].append({"id": uuid4().hex[:12], **uj})
        self.valtozott()

    def _lista(self, ma: date) -> dict:
        k, l = L.szezon(ma), self.adat["lista"]
        fent = next((g for g in L.gumi_allapot(self.adat["gumi"], None, self.motor)["szettek"] if g["fent"]), None)
        ki = {"most": k["most"]}
        villany = self.adat["auto"].get("hajtas") == "elektromos"
        for sz, tetelek in (SZEZON_MOTOR if self.motor else SZEZON).items():
            if self.motor and villany:
                tetelek = [t for t in tetelek if t[0] not in ("m_tank", "m_olaj")]
            kesz = l["kesz"].get(k[sz], [])
            gumi = "m_gumi" if self.motor and sz == "nyar" else "gumi"
            jo = fent and fent["min_profil"] is not None and fent["min_profil"] >= 2 if self.motor else fent and fent["evszak"] in ({"tel": "teli", "nyar": "nyari"}[sz], "negy") and fent["min_profil"] is not None and fent["min_profil"] >= (4 if sz == "tel" else 3)
            ki[sz] = {"ev": k[sz][:4], "tetelek": [{"id": a, "nev": b, "kesz": a in kesz or (a == gumi and bool(jo)), "auto": a == gumi and bool(jo)} for a, b in tetelek]
                      + [{"id": s["id"], "nev": s["nev"], "kesz": s["id"] in kesz, "sajat": True} for s in l["sajat"] if s["evszak"] == sz]}
        return ki

    def _lista_ment(self, d: dict) -> None:
        l, sz = self.adat["lista"], d.get("evszak")
        if sz not in SZEZON:
            raise Hiba("Ismeretlen évszak.")
        if nev := _szoveg(d.get("nev"), 60):
            l["sajat"].append({"id": uuid4().hex[:12], "nev": nev, "evszak": sz})
        elif t := _szoveg(d.get("tetel"), 20):
            k = l["kesz"].setdefault(L.szezon(dt_util.now().date())[sz], [])
            if d.get("kesz") and t not in k:
                k.append(t)
            elif not d.get("kesz") and t in k:
                k.remove(t)
        self.valtozott()

    def _ut_ment_kezi(self, d: dict) -> dict:
        tav = _szam(d.get("tav"), "km", 0.1, 5000)
        nap, ido = _datum(d.get("datum")), str(d.get("ido") or "12:00")
        try:
            kezd = datetime.fromisoformat(f"{nap}T{ido[:5]}").replace(tzinfo=dt_util.get_default_time_zone())
        except ValueError as h:
            raise Hiba("Hibás időpont.") from h
        perc = _egesz(d.get("perc"), "perc", 2880) or 0
        u = {"id": uuid4().hex[:12], "kezd": kezd.isoformat(timespec="minutes"), "vege": (kezd + timedelta(minutes=perc)).isoformat(timespec="minutes"), "tav": round(tav, 1), "perc": perc,
             "becsult": False, "forras": "kezi", "ar": self._ut_ar(tav), "honnan": None, "hova": None}
        self.adat["utak"].append(u)
        self.adat["utak"].sort(key=lambda x: x["kezd"])
        return u

    def _ut_ment_adat(self, d: dict) -> None:
        """Meglévő út céljának és megjegyzésének módosítása, vagy kézzel felvett út."""
        if d.get("id"):
            u = next((x for x in self.adat["utak"] if x["id"] == d["id"]), None)
            if u is None:
                raise Hiba("Ez az út már nincs meg.")
        else:
            u = self._ut_ment_kezi(d)
        if "cel" in d:
            u["cel"] = d["cel"] if d["cel"] in UTCEL else None
        for k, h in (("megj", 120), ("honnan", 60), ("hova", 60)):
            if k in d:
                u[k] = _szoveg(d[k], h) or None
        self.valtozott()

    def _utcel(self, honnan: str | None, hova: str | None) -> str | None:
        """Ugyanazon két hely között a legutóbbi jelölést veszi át."""
        if not honnan or not hova or honnan == hova:
            return None
        return next((u["cel"] for u in reversed(self.adat["utak"]) if u.get("cel") and {u["honnan"], u["hova"]} == {honnan, hova}), None)

    # ---- gumik ----
    async def _gumi_ment(self, d: dict) -> None:
        nev = _szoveg(d.get("nev"), 40)
        if not nev:
            raise Hiba("Adj nevet a szettnek.")
        uj = {"nev": nev, "evszak": d.get("evszak") if d.get("evszak") in ("nyari", "teli", "negy") else "nyari",
              "meret": _szoveg(d.get("meret"), 30), "gyartva": _szoveg(d.get("gyartva"), 12), "hol": _szoveg(d.get("hol"), 40),
              "profil": {k: _szam(d.get(k), "profilmélység", 0, 20, False) for k in KEREKEK}, "km_eddig": _egesz(d.get("km_eddig"), "futott km") or 0}
        g = self.adat["gumi"]
        if d.get("id"):
            i = next((i for i, x in enumerate(g["szettek"]) if x["id"] == d["id"]), None)
            if i is None:
                raise Hiba("Ez a szett már nincs meg.")
            if "km_eddig" not in d:
                uj["km_eddig"] = g["szettek"][i].get("km_eddig", 0)
            nap, km = _datum(d.get("fent_datum"), False), _egesz(d.get("fent_km"), "km")
            g["szettek"][i] = {**uj, "id": d["id"]}
            # a fent lévő szett felszerelése utólag is pontosítható
            if g.get("fent") == d["id"] and nap and (nap != g.get("fent_datum") or km != (None if g.get("fent_becsult") else g.get("fent_km"))):
                self._felszerel(d["id"], nap, km)
        else:
            uj["id"] = uuid4().hex[:12]
            nap, km = _datum(d.get("fent_datum")), _egesz(d.get("fent_km"), "km")
            g["szettek"].append(uj)
            if d.get("fent"):
                self._felszerel(uj["id"], nap, km)
        self.valtozott()

    def _felszerel(self, azon: str, nap: str, km: int | None) -> None:
        """Szett az autón az adott naptól. Km nélkül a naplóból számoljuk ki az akkori állást."""
        g, becsult = self.adat["gumi"], km is None
        if becsult:
            km = L.km_akkor(self.adat, nap, _datum(None), self.becsult_km())
        for x in g["szettek"]:
            if x["id"] == g.get("fent") and x["id"] != azon and km is not None and g.get("fent_km") is not None:
                x["km_eddig"] = x.get("km_eddig", 0) + max(0, km - g["fent_km"])
        g.update(fent=azon, fent_km=km, fent_datum=nap, fent_becsult=becsult and nap < _datum(None))

    async def gumicsere(self, azon: str, d: dict) -> None:
        """Másik szett felszerelése: a futott km a levett szetthez íródik."""
        g = self.adat["gumi"]
        uj = next((x for x in g["szettek"] if x["id"] == azon), None)
        if uj is None:
            raise Hiba("Ez a szett már nincs meg.")
        km, nap = _egesz(d.get("km"), "km"), _datum(d.get("datum"))
        for x in g["szettek"]:
            if x["id"] == g.get("fent") and x["id"] != azon:
                x["hol"] = _szoveg(d.get("hol"), 40) or x.get("hol", "")
        self._felszerel(azon, nap, km)
        await self.ment("koltseg", {"kat": "szerviz", "nev": f"{self.t('Gumicsere')}: {uj['nev']}", "osszeg": d.get("osszeg") or 0, "datum": nap, "km": _egesz(d.get("km"), "km")})

    # ---- parkolás ----
    async def parkol(self, lat: float | None = None, lon: float | None = None) -> None:
        """Parkolóhely mentése. Hely nélkül a telefon utolsó ismert helye."""
        if lat is None or lon is None:
            h = self._hely(self.hass.states.get(self.opcio[CONF_KOVETO])) if self.opcio.get(CONF_KOVETO) else None
            if h is None:
                raise Hiba("Nem tudom, hol a motor. Engedélyezd a helymeghatározást." if self.motor else "Nem tudom, hol az autó. Engedélyezd a helymeghatározást.")
            lat, lon = h[:2]
        self._parkol(round(float(lat), 5), round(float(lon), 5))
        self.valtozott()

    @callback
    def _parkol(self, lat: float, lon: float) -> None:
        self.adat["parkolas"] = {"lat": lat, "lon": lon, "ido": dt_util.now().isoformat(timespec="minutes"), "zona": self._zona([0, lat, lon]), "lejar": None, "szolt": False, "fizetve": False}
        if z := self._pzona():
            self.adat["parkolas"]["zona"] = z["nev"]
            if L.parkolas_dij(dt_util.now(), dt_util.now() + timedelta(hours=1), z):
                self.hass.async_create_task(self._ertesit(self.t("{0}: itt most fizetős a parkolás, {1} óránként.", z["nev"], self.t.penz(z["dij"]))))

    def _pzona(self) -> dict | None:
        """A mentett parkolóhelyhez tartozó fizetős zóna."""
        p = self.adat["parkolas"]
        jo = [(L.tav_m((p["lat"], p["lon"]), (z["lat"], z["lon"])), z) for z in self.adat["pzonak"]] if p else []
        jo = [(d, z) for d, z in jo if d <= z["sugar"]]
        return min(jo, key=lambda x: x[0])[1] if jo else None

    def _pzona_ment(self, d: dict) -> None:
        """Fizetős hely a mostani parkolóhelyből, vagy meglévő módosítása."""
        dij, tol, ig = _szam(d.get("dij"), "óradíj", 0.01, 20000), _szam(d.get("tol"), "kezdete", 0, 23), _szam(d.get("ig"), "vége", 1, 24)
        if tol >= ig:
            raise Hiba("A fizetős időszak vége legyen később, mint a kezdete.")
        uj = {"nev": _szoveg(d.get("nev"), 40) or self.t("Fizetős parkoló"), "dij": self._penz(dij), "tol": int(tol), "ig": int(ig), "hetvege": bool(d.get("hetvege")), "sugar": round(_szam(d.get("sugar") or 200, "sugár", 30, 3000))}
        regi = next((z for z in self.adat["pzonak"] if z["id"] == d.get("id")), None)
        if regi:
            regi.update(uj)
        else:
            if not (p := self.adat["parkolas"]):
                raise Hiba("Előbb ments parkolóhelyet, a fizetős hely annak a környéke lesz.")
            self.adat["pzonak"].append({"id": uuid4().hex[:12], **uj, "lat": p["lat"], "lon": p["lon"]})
            p["zona"] = uj["nev"]
        self.valtozott()

    @callback
    def _parkolas_zar(self) -> None:
        """Elinduláskor: ha fizetős helyen állt és még nincs díj, a becsült díj bekerül."""
        p, z = self.adat["parkolas"], self._pzona()
        if p and z and not p.get("fizetve"):
            kezd = dt_util.as_local(datetime.fromisoformat(p["ido"]))
            if dij := L.parkolas_dij(kezd, dt_util.now(), z, self.t.tized):
                self.adat["koltseg"].append({"id": uuid4().hex[:12], "datum": kezd.date().isoformat(), "kat": "parkolas", "nev": f"{self.t('Parkolás')}: {z['nev']}", "osszeg": dij, "km": None, "becsult": True})
        self.adat["parkolas"] = None

    async def parkolo_fizet(self, d: dict) -> None:
        """Kézzel beírt díj, opcionális lejárattal."""
        p = self.adat["parkolas"]
        nev = f"{self.t('Parkolás')}: {p['zona']}" if p and p.get("zona") else self.t("Parkolás")
        await self.ment("koltseg", {"kat": "parkolas", "nev": _szoveg(d.get("nev")) or nev, "osszeg": _szam(d.get("osszeg"), "összeg", 0.01, 100000), "datum": d.get("datum"), "kep": d.get("kep")})
        if p:
            p["fizetve"] = True
            if perc := _egesz(d.get("perc"), "perc", 1440):
                await self.parkolo_ido(perc)
        self.valtozott()

    @callback
    def _level(self, ev: Event) -> None:
        """Az IMAP integráció új levele: parkolási díj felismerése. Egy levelet csak egyszer dolgoz fel."""
        d = ev.data
        szoveg = f"{d.get('subject', '')}\n{d.get('text', '')}"
        tolt = L.toltes_levelbol(szoveg) if self.adat["auto"].get("hajtas", "uzemanyag") != "uzemanyag" else None
        dij = None if tolt else L.parkolas_levelbol(szoveg)
        if not tolt and dij is None:
            if self.adat["auto"].get("hajtas", "uzemanyag") != "uzemanyag" and re.search(L.TOLTES_SZO, f"{szoveg} {d.get('sender', '')}", re.I):
                self.hass.async_create_task(self._level_pdf(dict(d)))
            return
        autok = self.hass.config_entries.async_loaded_entries(DOMAIN)
        tiszta = lambda s: "".join(c for c in s.upper() if c.isalnum())  # noqa: E731
        rsz = tiszta(self.auto.get("rendszam") or "")
        # töltésnél csak a villanyautók között kell választani
        jelolt = [e for e in autok if not tolt or e.runtime_data.adat["auto"].get("hajtas", "uzemanyag") != "uzemanyag"]
        if len(jelolt) > 1 and (not rsz or rsz not in tiszta(szoveg)):
            return
        azon = str((d.get("headers") or {}).get("Message-ID") or [d.get("sender"), d.get("date"), dij, tolt])
        if azon in self.adat["levelek"]:
            return
        self.adat["levelek"] = [*self.adat["levelek"], azon][-100:]
        mikor = d.get("date")
        nap = (dt_util.as_local(mikor) if isinstance(mikor, datetime) and mikor.tzinfo else dt_util.now()).date().isoformat()
        reszlet = {} if tolt else L.parkolas_adatok(szoveg)
        if reszlet.get("rendszam") and rsz and reszlet["rendszam"] != rsz:
            return  # másik autó parkolása
        nap = reszlet.get("datum") or nap
        nev = f"{self.t('Parkolás')}: {reszlet['zona']}" if reszlet.get("zona") else self.t("Parkolás")
        if tolt:
            self._toltes_levelbol(tolt, tolt["datum"] or nap)
            return
        # a becsült díjat a valódi váltja fel
        becs = next((k for k in reversed(self.adat["koltseg"]) if k.get("becsult") and k["kat"] == "parkolas" and k["datum"] == nap), None)
        if becs:
            becs.update(osszeg=dij, **({"nev": nev} if reszlet.get("zona") else {}))
            becs.pop("becsult")
        else:
            self.adat["koltseg"].append({"id": uuid4().hex[:12], "datum": nap, "kat": "parkolas", "nev": nev, "osszeg": dij, "km": None})
            if self.adat["parkolas"]:
                self.adat["parkolas"]["fizetve"] = True
        self.valtozott()

    @callback
    def _mobil(self, ev: Event[EventStateChangedData]) -> None:
        """Az Android HA app „utolsó értesítés” szenzora: ugyanúgy dolgozza fel, mint egy levelet."""
        if (st := ev.data["new_state"]) is None or st.state in ("unknown", "unavailable", ""):
            return
        a = st.attributes
        szoveg = max((str(a.get(k) or "") for k in ("android.bigText", "android.text")), key=len)
        szoveg = f"{a.get('android.title') or ''}\n{szoveg or st.state}"
        if not re.search(r"kWh|parkol", szoveg, re.I):
            return
        self._level(Event("imap_content", {"text": szoveg, "sender": str(a.get("package", "")), "headers": {"Message-ID": f"mobil:{szoveg}"}}))

    def _toltesek(self, lista: list) -> None:
        """Egy képernyőkép összes töltése. A már meglévőket nem duplázza."""
        for t in lista[:20]:
            k = {"liter": round(_szam(t.get("liter"), "kWh", 0.1, 500), 2), "osszeg": _szam(t.get("osszeg"), "összeg", 0, 1e7), "kut": _szoveg(t.get("kut"))}
            self._toltes_levelbol(k, _datum(t.get("datum")), csendes=True)

    async def _level_pdf(self, d: dict) -> None:
        """Csatolt PDF-számla: a szövegét úgy dolgozzuk fel, mintha a levélben lett volna."""
        if d.get("pdf_volt") or not self.hass.services.has_service("imap", "fetch_part"):
            return
        pdf = [k for k, p in (d.get("parts") or {}).items() if p.get("content_type") == "application/pdf" or str(p.get("filename", "")).lower().endswith(".pdf")]
        for k in pdf[:3]:
            try:
                r = await self.hass.services.async_call("imap", "fetch_part", {"entry": d["entry_id"], "uid": str(d["uid"]), "part": k}, blocking=True, return_response=True)
                adat = b64decode(r["part_data"]) if str(r.get("content_transfer_encoding", "")).lower() == "base64" else b""
                szoveg = await self.hass.async_add_executor_job(pdf_szoveg, adat)
            except (HomeAssistantError, ValueError, KeyError) as h:
                _LOG.debug("A csatolmány nem olvasható: %s", h)
                continue
            if L.toltes_levelbol(szoveg):
                self._level(Event("imap_content", {**d, "text": f"{d.get('text', '')}\n{szoveg}", "pdf_volt": True}))
                return

    @callback
    def _toltes_levelbol(self, tolt: dict, nap: str, csendes: bool = False) -> None:
        """Ha ezt a töltést kézzel már felvették, csak az összeget pótolja."""
        volt = next((t for t in self.adat["toltes"] if t["datum"] == nap and abs(t["liter"] - tolt["liter"]) < 0.3), None)
        ossz = self._penz(tolt["osszeg"])
        if volt:
            volt.update(osszeg=ossz, ar=L.kerek(ossz / volt["liter"]))
        else:
            # úton ritkán tölt valaki a szokásos szintig, ezért résztöltésként kerül be
            self.adat["toltes"].append({"id": uuid4().hex[:12], "datum": nap, "km": self.becsult_km() if nap == dt_util.now().date().isoformat() else None,
                                        "liter": tolt["liter"], "osszeg": ossz, "ar": L.kerek(ossz / tolt["liter"]), "kut": tolt["kut"], "tele": False})
        self.valtozott()
        if not volt and not csendes:
            self.hass.async_create_task(self._ertesit(self.t("Töltés rögzítve: {0} kWh, {1}.", self.t.szam(tolt["liter"], 1), self.t.penz(ossz))))

    async def parkolo_ido(self, perc: int | None) -> None:
        """Fizetett idő vége, előtte 10 perccel szól."""
        if not self.adat["parkolas"]:
            raise Hiba("Most nincs mentett parkolóhely.")
        self.adat["parkolas"].update(lejar=(dt_util.now() + timedelta(minutes=perc)).isoformat(timespec="seconds") if perc else None, szolt=False)
        self.valtozott()

    async def _parkolo_or(self) -> None:
        p = self.adat["parkolas"]
        if not p or not p.get("lejar") or p.get("szolt"):
            return
        hatra = (datetime.fromisoformat(p["lejar"]) - dt_util.now()).total_seconds()
        if hatra <= 600:
            p["szolt"] = True
            self.valtozott()
            await self._ertesit(self.t("A parkolás {0} perc múlva lejár.", max(1, round(hatra / 60))) if hatra > 0 else self.t("Lejárt a parkolás."))

    def _celok(self) -> list[dict]:
        """Úti célok a navigáláshoz: a Home Assistant zónái."""
        ki = []
        for z in self.hass.states.async_all("zone"):
            if (h := self._hely(z)) and not z.attributes.get("passive"):
                ki.append({"nev": z.name, "lat": h[0], "lon": h[1], "otthon": z.entity_id == "zone.home"})
        return sorted(ki, key=lambda c: c["nev"])[:20]

    async def elvegez(self, azon: str, d: dict) -> None:
        """Teendő kész: költség mentése, következő esedékesség beállítása."""
        e = next((x for x in self.adat["emlekezteto"] if x["id"] == azon), None)
        if e is None:
            raise Hiba("Ez a teendő már nincs meg.")
        nap, km = _datum(d.get("datum")), _egesz(d.get("km"), "km")
        await self.ment("koltseg", {"kat": e.get("kat", "szerviz"), "nev": e["nev"], "osszeg": d.get("osszeg") or 0, "datum": nap, "km": km, "kesz": [azon]})

    def _leptet(self, azon: str, nap: str, km: int | None) -> None:
        """Elvégzett teendő: a következő esedékesség, vagy lekerül a listáról."""
        if e := next((x for x in self.adat["emlekezteto"] if x["id"] == azon), None):
            uj = L.kovetkezo(e, date.fromisoformat(nap), self.becsult_km() if km is None else km)
            self.adat["emlekezteto"] = [x for x in self.adat["emlekezteto"] if x["id"] != azon] + ([uj] if uj and (uj["datum"] or uj["km"]) else [])

    # ---- emlékeztetők ----
    async def _reggel(self, _most: datetime) -> None:
        await self.emlekeztet()
        await self.havi_osszefoglalo()
        await self.keves_uzemanyag()
        await self.fogyasztas_figyelo()

    async def emlekeztet(self) -> None:
        """Naponta egyszer: küszöbönként egy értesítés."""
        ma, km = dt_util.now().date(), self.becsult_km()
        valt = False
        for e in self.adat["emlekezteto"]:
            a = L.emlekezteto_allapot(e, ma, km)
            szint = L.ertesitendo(a)
            if not szint:
                continue
            e["szolt"], valt = szint, True
            reszek = []
            if a["nap"] is not None:
                reszek.append(self._napszo(a["nap"]))
            if a["hatra_km"] is not None:
                reszek.append(self.t("még {0} km", a["hatra_km"]) if a["hatra_km"] >= 0 else self.t("{0} km-rel túllépve", -a["hatra_km"]))
            szoveg = f"{e['nev']}: {', '.join(reszek)}"
            self.hass.bus.async_fire(f"{DOMAIN}_emlekezteto", {"auto": self.auto["nev"], "nev": e["nev"], "nap": a["nap"], "km": a["hatra_km"], "szoveg": szoveg})
            await self._ertesit(szoveg)
        for i in self.adat["irat"]:
            a = L.emlekezteto_allapot(i, ma, None)
            if szint := L.ertesitendo(a):
                i["szolt"], valt = szint, True
                await self._ertesit(f"{i['nev']}: {self._napszo(a['nap'])}")
        if (sz := L.szezon_szoljon(ma)) and self.adat["lista"]["szolt"] != (kulcs := L.szezon(ma)[sz]):
            self.adat["lista"]["szolt"], valt = kulcs, True
            if hatra := sum(not t["kesz"] for t in self._lista(ma)[sz]["tetelek"]):
                await self._ertesit(self.t(("Téli tárolás, hátralévő teendők: {0}." if sz == "tel" else "Szezonkezdés, hátralévő teendők: {0}.") if self.motor else "Téli felkészítés, hátralévő teendők: {0}." if sz == "tel" else "Nyári felkészítés, hátralévő teendők: {0}.", hatra))
        if valt:
            self.valtozott()

    def _napszo(self, n: int) -> str:
        return self.t("ma jár le") if n == 0 else self.t("még {0} nap", n) if n > 0 else self.t("lejárt {0} napja", -n)

    def _kell(self, mit: str) -> bool:
        return (self.adat["auto"].get("ertesit") or {}).get(mit, True)

    async def havi_osszefoglalo(self) -> None:
        """A hónap első napjaiban egyszer: mennyi volt az előző hónap."""
        ma = dt_util.now().date()
        elozo, elotte = L.honap_plusz(ma, -1), L.honap_plusz(ma, -2)
        kulcs = elozo.isoformat()[:7]
        if ma.day > 5 or self.adat.get("havi_szolt") == kulcs:
            return
        o = self.osszes()
        self.adat["havi_szolt"] = kulcs
        self.valtozott()
        if not self._kell("havi") or not (h := o["havi"].get(kulcs)):
            return
        ossz = lambda x: sum(v for k, v in x.items() if k != "km")  # noqa: E731
        r = [f"{elozo.year}. {elozo.month:02d}.: {self.t.penz(ossz(h))}, {self.t.szam(h['km'])} km."]
        if e := o["havi"].get(elotte.isoformat()[:7]):
            d = ossz(h) - ossz(e)
            r.append(self.t("Ugyanannyi, mint az előző hónapban.") if not round(d, 2) else self.t("Az előző hónapnál {0} több." if d > 0 else "Az előző hónapnál {0} kevesebb.", self.t.penz(abs(d))))
        nagy = max(((v, k) for k, v in h.items() if k not in ("km", "uzemanyag")), default=(0, ""))
        if nagy[0]:
            nevek = {"szerviz": "Szerviz", "biztositas": "Biztosítás", "parkolas": "Parkolás", "egyeb": "Matrica, egyéb"}
            r.append(f"{self.t(nevek[nagy[1]])}: {self.t.penz(nagy[0])}.")
        if elozo.month == 12:
            ev = [h for k, h in o["havi"].items() if k[:4] == str(elozo.year)]
            r.append(self.t("Az egész év: {0} és {1} km.", self.t.penz(sum(map(ossz, ev))), self.t.szam(sum(h["km"] for h in ev))))
        await self._ertesit(" ".join(r))

    async def keves_uzemanyag(self) -> None:
        """Tankolásonként egyszer szól, ha a becsült hatótáv elfogy."""
        o = self.osszes()
        h = o["hatotav"]
        if not h or h["km"] > max(60, h["teljes"] * 0.12) or self.adat.get("keves_szolt") == h["id"] or not self._kell("keves"):
            return
        self.adat["keves_szolt"] = h["id"]
        self.valtozott()
        r = [self.t("Kb. {0} km-re elég még az üzemanyag.", h["km"])]
        azon = self.opcio.get(CONF_AR)
        if (ar := self._ertek(azon)) is not None:
            t = 1 if ar >= 20 else 3
            r.append(self.t("Az ár most {0} {1}/l.", self.t.szam(ar, t), self.t.jel))
            v = self.hass.states.get(azon).attributes.get("valtozas")
            if isinstance(v, (int, float)) and v:
                r.append(self.t("Egy hét alatt {0} {1} drágulás." if v > 0 else "Egy hét alatt {0} {1} csökkenés.", self.t.szam(abs(v), t), self.t.jel))
        await self._ertesit(" ".join(r))

    async def fogyasztas_figyelo(self) -> None:
        """Egyszer szól, amikor tartósan megugrik; ha visszaáll, újra éles."""
        o, volt = self.osszes(), self.adat.get("fogy_szolt", {})
        uj = {k: bool(o[k]["megugrott"]) for k in ("tank", "tolt")}
        for k, e in (("tank", "l"), ("tolt", "kWh")):
            if (m := o[k]["megugrott"]) and not volt.get(k) and self._kell("fogy"):
                await self._ertesit(self.t("A fogyasztás {0}%-kal nőtt: {1} helyett {2} {3}/100 km. Nézd meg a guminyomást és a fékeket.", m["szazalek"], self.t.szam(m["eddig"], 1), self.t.szam(m["most"], 1), e))
        if uj != volt:
            self.adat["fogy_szolt"] = uj
            self.valtozott()

    async def _ertesit(self, szoveg: str) -> None:
        cel = self.opcio.get(CONF_ERTESITES)
        if not cel:
            return
        nev = cel.removeprefix("notify.")
        if not self.hass.services.has_service("notify", nev):
            _LOG.warning("Nincs ilyen értesítő: notify.%s", nev)
            return
        await self.hass.services.async_call("notify", nev, {"title": self.auto["nev"], "message": szoveg})

    # ---- útnapló ----
    def _hely(self, st: State | None) -> tuple[float, float, float | None] | None:
        if st is None or st.attributes.get(ATTR_LATITUDE) is None or st.attributes.get(ATTR_LONGITUDE) is None:
            return None
        return float(st.attributes[ATTR_LATITUDE]), float(st.attributes[ATTR_LONGITUDE]), st.attributes.get("gps_accuracy")

    async def ut_indul(self, lat: float | None = None, lon: float | None = None) -> None:
        """Ismételt indításra nem kezd újat (CarPlay-újracsatlakozás). A telefon átadhatja a pontos helyét."""
        if lat is None and not self.opcio.get(CONF_KOVETO):
            raise Hiba("Az útnaplóhoz válassz helymeghatározót az integráció beállításaiban.")
        if self.ut is not None:
            return
        most = dt_util.utcnow().timestamp()
        self.ut = L.Utepito(most)
        self._parkolas_zar()
        if lat is not None and lon is not None:
            self.ut.pontok.append([round(most), round(lat, 5), round(lon, 5)])
        elif h := self._hely(self.hass.states.get(self.opcio[CONF_KOVETO])):
            # az első pont lehet régebbi, de az autó onnan indul
            if h[2] is None or h[2] <= L.MAX_PONTOSSAG:
                self.ut.pontok.append([round(most), round(h[0], 5), round(h[1], 5)])
        self._ut_ment()

    @callback
    def _ut_ment(self) -> None:
        self.adat["folyamatban"] = None if self.ut is None else {"kezd": self.ut.kezd, "pontok": self.ut.pontok}
        self.valtozott()

    @callback
    def _mozgas(self, ev: Event[EventStateChangedData]) -> None:
        if self.ut is None or (h := self._hely(ev.data["new_state"])) is None:
            return
        if self.ut.pont(ev.data["new_state"].last_updated.timestamp(), *h):
            self._ut_ment()

    async def _ut_or(self, _most: datetime) -> None:
        """Elfelejtett út lezárása, lejáró parkolás."""
        await self._parkolo_or()
        await self._toltes_or()
        if self.ut and dt_util.utcnow().timestamp() - self.ut.utolso > AUTO_VEGE:
            await self.ut_vege()

    async def ut_vege(self, lat: float | None = None, lon: float | None = None) -> None:
        """Lezárás. A nagy hézagokat szakaszonként a Waze útvonala tölti ki, ha elérhető."""
        ut, self.ut = self.ut, None
        if ut is None:
            return
        if lat is not None and lon is not None:
            ut.pont(dt_util.utcnow().timestamp(), lat, lon)
        tav, becsult, forras = ut.tav_km, ut.hezagos, "gps"
        if len(ut.pontok) >= 2 and becsult and (w := await self._waze_tav(ut.pontok)):
            tav, forras = w, "waze"
        if ut.pontok:
            self._parkol(*ut.pontok[-1][1:])
        if tav < MIN_UT_KM:
            self._ut_ment()
            return
        koltseg = self._ut_ar(tav)
        vege = max(ut.utolso, ut.kezd + 60)
        azon = uuid4().hex[:12]
        helyi = lambda ts: dt_util.as_local(dt_util.utc_from_timestamp(ts)).isoformat(timespec="minutes")  # noqa: E731
        self.adat["utak"].append({
            "id": azon, "kezd": helyi(ut.kezd), "vege": helyi(vege), "tav": round(tav, 1), "perc": max(1, round((vege - ut.kezd) / 60)),
            "becsult": becsult, "forras": forras, "ar": koltseg, "honnan": self._zona(ut.pontok[0]), "hova": self._zona(ut.pontok[-1])})
        uj = self.adat["utak"][-1]
        uj["cel"] = self._utcel(uj["honnan"], uj["hova"])
        self.pontok[azon] = ut.pontok
        self._regi_pontok()
        await self._pont_tar.async_save(self.pontok)
        self._ut_ment()
        await self.keves_uzemanyag()

    def _regi_pontok(self) -> None:
        """A nyers útvonal csak a beállított ideig marad meg, a táv és a költség végig."""
        nap = int(self.opcio.get(CONF_PONTOK_NAP, 365))
        hatar = (dt_util.now() - timedelta(days=nap)).isoformat()
        for u in self.adat["utak"]:
            if u["kezd"] < hatar:
                self.pontok.pop(u["id"], None)

    def _zona(self, p: list) -> str | None:
        """A legközelebbi ismert zóna neve 250 méteren belül."""
        jo = []
        for z in self.hass.states.async_all("zone"):
            if h := self._hely(z):
                d = L.tav_m((p[1], p[2]), h[:2])
                if d <= max(250, float(z.attributes.get("radius", 0))):
                    jo.append((d, z.name))
        return min(jo)[1] if jo else None

    async def _waze_tav(self, pontok: list) -> float | None:
        """Szakaszok összege: rövid szakasz GPS-ből, hosszú a Waze-ből. Legfeljebb 10 lekérdezés."""
        hossz = [L.tav_m(a[1:], b[1:]) / 1000 for a, b in zip(pontok, pontok[1:])]
        kell = [i for i, h in enumerate(hossz) if h > 1]
        if not kell or len(kell) > 10:
            return None
        ossz = sum(h for i, h in enumerate(hossz) if i not in kell)
        for i in kell:
            if (w := await self._waze(pontok[i], pontok[i + 1])) is None:
                return None
            ossz += max(w, hossz[i])
        return ossz

    async def _waze(self, a: list, b: list) -> float | None:
        if not self.hass.services.has_service("waze_travel_time", "get_travel_times"):
            return None
        try:
            v = await self.hass.services.async_call(
                "waze_travel_time", "get_travel_times",
                {"origin": f"{a[1]}, {a[2]}", "destination": f"{b[1]}, {b[2]}", "region": self.opcio.get(CONF_WAZE_REGIO, "eu"), "units": "metric"},
                blocking=True, return_response=True)
            return float(v["routes"][0]["distance"])
        except Exception as h:  # noqa: BLE001 - külső szolgáltatás hibája nem viheti el az utat
            _LOG.warning("A Waze nem adott távolságot: %s", h)
            return None
