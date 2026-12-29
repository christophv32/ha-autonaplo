"""Szövegek a Home Assistant nyelvén. A kulcs maga a magyar mondat."""
from __future__ import annotations

import json
from pathlib import Path

from homeassistant.exceptions import HomeAssistantError

NYELVEK = ("en", "de", "sk", "ro", "sr")
MAPPA = Path(__file__).parent / "frontend" / "nyelv"
JEL_PENZ = {"HUF": "Ft", "EUR": "€", "RON": "lei", "RSD": "din", "CZK": "Kč", "PLN": "zł", "GBP": "£", "CHF": "CHF"}


class Hiba(HomeAssistantError):
    """Lefordítható hiba."""

    def __init__(self, kulcs: str, *ertek) -> None:
        super().__init__(behelyez(kulcs, ertek))
        self.kulcs, self.ertek = kulcs, ertek


def behelyez(s: str, ertek) -> str:
    for i, e in enumerate(ertek):
        s = s.replace(f"{{{i}}}", str(e))
    return s


def betolt(nyelv: str) -> dict[str, str]:
    """Szótár; nem támogatott nyelvnél angol. Fájlt olvas, háttérszálon hívandó."""
    ny = (nyelv or "hu")[:2].lower()
    if ny == "hu":
        return {}
    f = MAPPA / f"{ny if ny in NYELVEK else 'en'}.json"
    return json.loads(f.read_text(encoding="utf-8"))


class Szotar:
    """Fordít, számot és pénzt formáz."""

    def __init__(self, szavak: dict[str, str], nyelv: str, penznem: str) -> None:
        self.szavak, self.nyelv, self.penznem = szavak, (nyelv or "hu")[:2].lower(), penznem or "HUF"
        self.jel = JEL_PENZ.get(self.penznem, self.penznem)
        self.tized = 0 if self.penznem == "HUF" else 2

    def __call__(self, kulcs: str, *ertek) -> str:
        return behelyez(self.szavak.get(kulcs, kulcs), ertek)

    def szam(self, n: float | None, t: int = 0) -> str:
        if n is None:
            return "–"
        e, _, m = f"{n:,.{t}f}".partition(".")
        ezres, tizedes = {"en": (",", "."), "de": (".", ","), "ro": (".", ","), "sr": (".", ",")}.get(self.nyelv, (" ", ","))
        if self.nyelv not in ("hu", *NYELVEK):
            ezres, tizedes = ",", "."
        return e.replace(",", ezres) + (tizedes + m if m else "")

    def penz(self, n: float | None) -> str:
        return f"{self.szam(n, self.tized)} {self.jel}"
