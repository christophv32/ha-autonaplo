"""Szerviztörténet PDF-ben. Szinkron, háttérszálon fut."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from .nyelv import Szotar

HO = ["január", "február", "március", "április", "május", "június", "július", "augusztus", "szeptember", "október", "november", "december"]
BETUK = Path(__file__).parent / "betuk"


def _tiszta(s: str) -> str:
    """A betűkészletben nem szereplő jelek (pl. emoji) kihagyása."""
    return "".join(c for c in str(s) if 32 <= ord(c) < 0x180 or c in "ȘșȚț–—‘’“”„•…€×")


def keszit(o: dict, koltseggel: bool, t: Szotar) -> bytes:
    """Az összesítésből PDF."""
    from fpdf import FPDF

    a, _sz = o["auto"], t.szam

    def _nap(d: str) -> str:
        x = date.fromisoformat(d[:10])
        return f"{x.year}. {t(HO[x.month - 1])} {x.day}." if t.nyelv == "hu" else f"{x.day}. {x.month}. {x.year}" if t.nyelv in ("de", "sk", "sr") else f"{x.day:02d}/{x.month:02d}/{x.year}"

    class Lap(FPDF):
        def footer(self) -> None:
            self.set_y(-14)
            self.set_font("L", size=8)
            self.set_text_color(110)
            self.cell(0, 5, t("Készült: {0} A tulajdonos saját nyilvántartása alapján.", _nap(o["ma"])))
            self.set_x(self.l_margin)
            self.cell(0, 5, t("{0}. oldal", self.page_no()), align="R")

    p = Lap(format="A4")
    p.set_margins(18, 16, 18)
    p.set_auto_page_break(True, 20)
    p.add_font("L", "", BETUK / "LiberationSans-Regular.ttf")
    p.add_font("L", "B", BETUK / "LiberationSans-Bold.ttf")
    p.set_title(f"{t('Szerviztörténet')}, {_tiszta(a['nev'])}")
    p.set_lang(t.nyelv)
    p.add_page()
    w = p.epw

    p.set_font("L", "B", 22)
    p.multi_cell(w, 10, _tiszta(a["nev"]), new_x="LMARGIN", new_y="NEXT")
    p.set_font("L", size=12)
    p.set_text_color(80)
    p.cell(w, 7, t("Szerviztörténet") + (f", {t('rendszám')}: {_tiszta(a['rendszam'])}" if a.get("rendszam") else ""), new_x="LMARGIN", new_y="NEXT")
    p.ln(4)
    p.set_text_color(0)
    p.set_font("L", size=11)
    if o["km"] is not None:
        p.cell(w, 6.5, f"{t('Kilométeróra')}: {_sz(o['km'])} km ({_nap(o['km_datum'])})", new_x="LMARGIN", new_y="NEXT")
    if o["atlag"]:
        p.cell(w, 6.5, f"{t('Átlagfogyasztás')}: {_sz(o['atlag'], 1)} {'kWh' if o['hajtas'] == 'elektromos' else 'l'}/100 km", new_x="LMARGIN", new_y="NEXT")
    m = sorted((k for k in o["koltseg"] if k["kat"] == "szerviz"), key=lambda k: k["datum"], reverse=True)
    if koltseggel and m:
        p.cell(w, 6.5, f"{t('Szervizre költve összesen')}: {t.penz(sum(k['osszeg'] for k in m))}", new_x="LMARGIN", new_y="NEXT")

    if not m:
        p.ln(6)
        p.cell(w, 7, t("Még nincs rögzített szervizmunka."), new_x="LMARGIN", new_y="NEXT")
    ev = None
    for k in m:
        if p.will_page_break(24 if k["datum"][:4] != ev else 13):
            p.add_page()
        if k["datum"][:4] != ev:
            ev = k["datum"][:4]
            p.ln(5)
            p.set_font("L", "B", 14)
            p.cell(w, 9, ev, border="B", new_x="LMARGIN", new_y="NEXT")
            p.ln(1.5)
        p.set_font("L", "B", 11)
        y = p.get_y()
        jobb = 38 if koltseggel else 0
        p.multi_cell(w - jobb, 6, _tiszta(k["nev"]), new_x="LMARGIN", new_y="NEXT")
        ala = p.get_y()
        if koltseggel and k["osszeg"]:
            p.set_xy(p.l_margin + w - jobb, y)
            p.cell(jobb, 6, t.penz(k["osszeg"]), align="R")
            p.set_xy(p.l_margin, ala)
        p.set_font("L", size=10)
        p.set_text_color(80)
        p.cell(w, 5, _nap(k["datum"]) + (f"  {_sz(k['km'])} km" if k.get("km") is not None else ""), new_x="LMARGIN", new_y="NEXT")
        p.set_text_color(0)
        p.ln(2)

    if o["gumi"]["szettek"]:
        if p.will_page_break(20 + 12 * len(o["gumi"]["szettek"])):
            p.add_page()
        p.ln(5)
        p.set_font("L", "B", 14)
        p.cell(w, 9, t("Gumik"), border="B", new_x="LMARGIN", new_y="NEXT")
        p.ln(1.5)
        for g in o["gumi"]["szettek"]:
            p.set_font("L", "B", 11)
            p.cell(w, 6, _tiszta(g["nev"]) + (f" ({t('felszerelve')})" if g["fent"] else ""), new_x="LMARGIN", new_y="NEXT")
            p.set_font("L", size=10)
            p.set_text_color(80)
            r = [f"{t('méret')}: {_tiszta(g['meret'])}" if g.get("meret") else "", f"{t('gyártva')}: {_tiszta(g['gyartva'])}" if g.get("gyartva") else "",
                 f"{t('legkisebb profil')}: {_sz(g['min_profil'], 1)} mm" if g.get("min_profil") is not None else "", f"{t('futott')}: {_sz(g['km_ossz'])} km" if g.get("km_ossz") else ""]
            p.cell(w, 5, ", ".join(x for x in r if x), new_x="LMARGIN", new_y="NEXT")
            p.set_text_color(0)
            p.ln(2)
    return bytes(p.output())
