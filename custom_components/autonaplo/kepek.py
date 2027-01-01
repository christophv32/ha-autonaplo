"""Fotók: helyi felismerés, tárolás és PDF letöltés."""
from __future__ import annotations

import asyncio
import csv
import logging
import re
from io import BytesIO
from http import HTTPStatus
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

import aiohttp
from aiohttp import web
from homeassistant.components.http import KEY_HASS, HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util

from . import csvfajl
from . import logika as L
from .blokk import ertelmez, ismert_kut
from .const import CONF_OCR, DOMAIN, OCR_CIMEK

_LOG = logging.getLogger(__name__)
MAX = 10 * 1024 * 1024
AZON = re.compile(r"^[0-9a-f]{12}$")


def pdf_szoveg(adat: bytes) -> str:
    """Egy számla szövege, legfeljebb öt oldal. Háttérszálon hívandó."""
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    if adat[:4] != b"%PDF" or len(adat) > MAX:
        raise ValueError("Ez nem PDF-számla.")
    try:
        return "\n".join(o.extract_text() or "" for o in PdfReader(BytesIO(adat)).pages[:5])
    except (PyPdfError, ValueError, KeyError, TypeError, RecursionError) as h:
        raise ValueError("Ezt a PDF-et nem tudom elolvasni.") from h


def kep_tipus(adat: bytes) -> str | None:
    """A kép típusa a tartalma alapján."""
    if adat[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if adat[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    return "image/webp" if adat[:4] == b"RIFF" and adat[8:12] == b"WEBP" else None


def mappa(hass: HomeAssistant, entry_id: str) -> Path:
    """Nem nyilvános mappa a beállítások mellett, a biztonsági mentés része."""
    return Path(hass.config.path("autonaplo_kepek", entry_id))


async def olvas(hass: HomeAssistant, naplo, adat: bytes, mod: str = "") -> list[str]:
    """Szövegsorok a helyi blokkolvasótól."""
    kert = naplo.opcio.get(CONF_OCR)
    cimek = [kert.rstrip("/")] if kert else list(OCR_CIMEK)
    s = async_get_clientsession(hass)
    for c in cimek:
        try:
            async with s.post(f"{c}/olvas{mod}", data=adat, timeout=aiohttp.ClientTimeout(total=100, connect=5)) as v:
                j = await v.json()
                if "hiba" in j:
                    raise ValueError(j["hiba"])
                return [str(x) for x in j["sorok"]]
        except (aiohttp.ClientError, asyncio.TimeoutError) as h:
            _LOG.debug("A blokkolvasó nem érhető el itt: %s (%s)", c, h)
    raise ConnectionError


class _Alap(HomeAssistantView):
    requires_auth = True

    def _naplo(self, request: web.Request, azon: str):
        e = next((e for e in request.app[KEY_HASS].config_entries.async_loaded_entries(DOMAIN) if e.entry_id == azon), None)
        if e is None:
            raise web.HTTPNotFound
        return e.runtime_data


class KepView(_Alap):
    """Feltöltés és felismerés."""

    url = "/api/autonaplo/{auto}/kep/{mit}"
    name = "api:autonaplo:kep"

    async def post(self, request: web.Request, auto: str, mit: str) -> web.Response:
        n, hass = self._naplo(request, auto), request.app[KEY_HASS]
        if mit not in ("blokk", "km", "szamla", "parkolas", "irat", "toltes", "auto") or (request.content_length or 0) > MAX:
            return self.json_message("Hibás kérés.", HTTPStatus.BAD_REQUEST)
        request._client_max_size = MAX  # noqa: SLF001 - az alapértelmezés 1-16 MB közötti, itt szűkebb a saját korlát
        adat = await request.read()
        if mit == "toltes" and adat[:4] == b"%PDF":
            try:
                t = L.toltes_levelbol(await hass.async_add_executor_job(pdf_szoveg, adat))
            except ValueError as h:
                return self.json({"hiba": n.t(str(h))})
            return self.json(t or {"hiba": n.t("Nem találtam biztos kWh-t és összeget, írd be kézzel.")})
        if kep_tipus(adat) not in (("image/jpeg", "image/png", "image/webp") if mit == "auto" else ("image/jpeg",)):
            return self.json_message(n.t("Csak JPEG képet fogadok."), HTTPStatus.BAD_REQUEST)
        ki: dict = {}
        if mit != "km":
            azon = uuid4().hex[:12]
            m = mappa(hass, auto)

            def ir() -> None:
                m.mkdir(parents=True, exist_ok=True)
                (m / f"{azon}.jpg").write_bytes(adat)

            await hass.async_add_executor_job(ir)
            ki["kep"] = azon
        if mit not in ("szamla", "irat", "auto"):
            try:
                if mit == "km":
                    try:
                        sorok = await olvas(hass, n, adat, "?km=1")
                    except ValueError:  # régebbi blokkolvasó, ami még nem ismeri
                        sorok = await olvas(hass, n, adat)
                else:
                    sorok = await olvas(hass, n, adat)
                if mit == "blokk":
                    e = ertelmez(sorok)
                    if not e["biztos"]:
                        try:  # távoli vagy ferde fotó: még egyszer, ráközelítve
                            e2 = ertelmez(await olvas(hass, n, adat, "?kozel=1"))
                            if e2["biztos"] or (e2["liter"] and not e["liter"]):
                                e = {k: v if v not in (None, []) else e[k] for k, v in e2.items() if k != "figyelmeztetes"} | {"figyelmeztetes": e2["figyelmeztetes"]}
                        except (ConnectionError, ValueError, KeyError):
                            pass
                    if e["deviza"] and e["deviza"] != n.t.penznem:  # külföldi blokk: az összeget át kell váltani
                        e["eredeti"], e["osszeg"], e["kedvezmeny"] = e["osszeg"], None, None
                    e["kut"] = ismert_kut(e["kut"], [t["kut"] for t in n.adat["tankolas"] if t.get("kut")])
                    ki |= e
                    ki["figyelmeztetes"] = [n.t(f) for f in ki["figyelmeztetes"]]
                elif mit == "toltes":
                    ki["tobb"] = L.toltes_lista("\n".join(sorok))
                    ki |= L.toltes_levelbol("\n".join(sorok)) or {"hiba": n.t("Nem találtam biztos kWh-t és összeget, írd be kézzel.")}
                elif mit == "km":
                    ki["km"], ki["elso"] = L.km_kepbol(sorok, n.becsult_km()), n.becsult_km() is None
                else:
                    ki["osszeg"] = L.parkolas_levelbol("parkolás\n" + "\n".join(sorok))
            except ConnectionError:
                ki["hiba"] = n.t("Nem érem el a blokkolvasó kiegészítőt. Fut?")
            except (ValueError, KeyError) as h:
                ki["hiba"] = n.t(str(h) or "Nem sikerült elolvasni.")
        return self.json(ki)


class KepLekeres(_Alap):
    """Mentett fotó megjelenítése."""

    url = "/api/autonaplo/{auto}/foto/{azon}"
    name = "api:autonaplo:foto"

    async def get(self, request: web.Request, auto: str, azon: str) -> web.StreamResponse:
        self._naplo(request, auto)
        if not AZON.match(azon):
            raise web.HTTPNotFound
        f = mappa(request.app[KEY_HASS], auto) / f"{azon}.jpg"

        def fej() -> bytes:
            if not f.is_file():
                return b""
            with f.open("rb") as be:
                return be.read(12)

        # az autó saját képe átlátszó PNG vagy WebP is lehet, a fájlnév akkor is .jpg
        if not (tipus := kep_tipus(await request.app[KEY_HASS].async_add_executor_job(fej))):
            raise web.HTTPNotFound
        return web.FileResponse(f, headers={"Content-Type": tipus, "Cache-Control": "private, max-age=3600", "X-Content-Type-Options": "nosniff"})


class PdfView(_Alap):
    """Szerviztörténet."""

    url = "/api/autonaplo/{auto}/szerviztortenet.pdf"
    name = "api:autonaplo:pdf"

    async def get(self, request: web.Request, auto: str) -> web.Response:
        from .pdf import keszit

        n = self._naplo(request, auto)
        adat = await request.app[KEY_HASS].async_add_executor_job(keszit, n.osszes(), request.query.get("koltseg") != "0", n.t)
        return web.Response(body=adat, content_type="application/pdf", headers={"Content-Disposition": 'attachment; filename="szerviztortenet.pdf"'})


class ImportView(_Alap):
    """CSV vagy ZIP beolvasása. ?ment=1 nélkül csak előnézet."""

    url = "/api/autonaplo/{auto}/import"
    name = "api:autonaplo:import"

    async def post(self, request: web.Request, auto: str) -> web.Response:
        n = self._naplo(request, auto)
        if (request.content_length or 0) > MAX:
            return self.json_message(n.t("Túl nagy fájl."), HTTPStatus.BAD_REQUEST)
        request._client_max_size = MAX  # noqa: SLF001
        adat = await request.read()
        try:
            be = await request.app[KEY_HASS].async_add_executor_job(csvfajl.beolvas, adat, dt_util.now().date().isoformat(), n.t.penznem, n.auto["nev"], request.query.get("jarmu"))
        except (ValueError, csv.Error) as h:
            return self.json_message(n.t(str(h) if isinstance(h, ValueError) else "Ezt a fájlt nem tudom CSV-ként olvasni."), HTTPStatus.BAD_REQUEST)
        return self.json(n.importal(be, request.query.get("ment") == "1"))


def _csv(szoveg: str, nev: str) -> web.Response:
    return web.Response(body=szoveg.encode(), headers={"Content-Type": "text/csv; charset=utf-8", "Content-Disposition": f"attachment; filename*=UTF-8''{quote(nev)}"})


class ExportView(_Alap):
    """Tankolások és költségek Fuelio formátumban."""

    url = "/api/autonaplo/{auto}/export.csv"
    name = "api:autonaplo:export"

    async def get(self, request: web.Request, auto: str) -> web.Response:
        o = self._naplo(request, auto).osszes()
        kwh = o["hajtas"] == "elektromos" or request.query.get("mit") == "toltes"
        return _csv(csvfajl.fuelio(o["auto"], o["tolt" if kwh else "tank"]["sorok"], o["koltseg"], kwh), "autonaplo.csv")


class UtakView(_Alap):
    """Útnyilvántartás, hónapra és célra szűrve."""

    url = "/api/autonaplo/{auto}/utak.csv"
    name = "api:autonaplo:utak"

    async def get(self, request: web.Request, auto: str) -> web.Response:
        ho, cel = request.query.get("ho", ""), request.query.get("cel", "")
        n = self._naplo(request, auto)
        u = [x for x in n.adat["utak"] if x["kezd"].startswith(ho) and (not cel or (x.get("cel") or "nincs") == cel)]
        return _csv(csvfajl.utnaplo(u, n.t), "utnyilvantartas.csv")
