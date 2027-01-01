"""0.6: több tételes szerviz, adatlap, átlagár, erőforrás."""
from custom_components.autonaplo import csvfajl
from custom_components.autonaplo.const import VERZIO
from custom_components.autonaplo.nyelv import Szotar
from custom_components.autonaplo.pdf import keszit
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

from .test_ha import fel

KARTYA = "/autonaplo_fajlok/autonaplo-card.js"


async def test_tobb_tetel(hass):
    n = (await fel(hass)).runtime_data
    await n.ment("oraallas", {"km": 100000, "datum": "2026-01-01"})
    for nev, km in (("Olajcsere", 15000), ("Levegőszűrő", 30000), ("Műszaki", None)):
        await n.ment("emlekezteto", {"nev": nev, "datum": "2026-02-01", "ismet_km": km, "ismet_ho": 12 if km else None})
    a, b, c = (e["id"] for e in n.adat["emlekezteto"])
    await n.ment("koltseg", {"kat": "szerviz", "nev": "", "km": 101000, "datum": "2026-02-01", "osszeg": "", "kesz": [a, b, "nincs"],
                             "tetelek": [{"nev": "Olaj", "osszeg": 30000}, {"nev": "Szűrő", "osszeg": 5000.4}, {"nev": "", "osszeg": 9}, "x"]})
    k = n.adat["koltseg"][0]
    assert k["osszeg"] == 35000 and k["nev"] == "Olaj, Szűrő" and len(k["tetelek"]) == 2
    e = {x["id"]: x for x in n.adat["emlekezteto"]}
    assert e[a]["km"] == 116000 and e[b]["km"] == 131000 and e[a]["datum"] == "2027-02-01" and e[c]["datum"] == "2026-02-01"
    # módosításnál a teendők nem lépnek tovább, a beírt végösszeg megmarad
    await n.ment("koltseg", {**k, "osszeg": 40000, "kesz": [a]})
    assert n.adat["koltseg"][0]["osszeg"] == 40000 and {x["id"]: x for x in n.adat["emlekezteto"]}[a]["km"] == 116000
    # a nem ismétlődő teendő lekerül
    await n.elvegez(c, {"osszeg": 1})
    assert c not in {x["id"] for x in n.adat["emlekezteto"]}
    cs = csvfajl.fuelio(n.auto, [], n.adat["koltseg"])
    assert "Olaj, Szűrő" in cs and csvfajl.beolvas(cs.encode(), "2026-12-31")["koltseg"][0]["osszeg"] == 40000
    for i in range(3):
        await n.ment("tankolas", {"liter": 40, "osszeg": 24000, "km": 102000 + i * 500, "datum": f"2026-0{i + 3}-01"})
    assert keszit(n.osszes(), True, Szotar({}, "hu", "HUF"))[:4] == b"%PDF"


async def test_adatlap_es_vetelar(hass):
    n = (await fel(hass)).runtime_data
    await n.ment("adatlap", {"olaj": " 5W-30 ", "akku": "", "idegen": "x"})
    await n.ment("auto", {"vetelar": 1500000, "mai_ertek": None})
    assert n.auto["adatlap"] == {"olaj": "5W-30"} and n.auto["vetelar"] == 1500000 and n.osszes()["auto"]["mai_ertek"] is None


async def test_atlagar(hass):
    hass.states.async_set("sensor.benzin", "600")
    n = (await fel(hass, ar_szenzor="sensor.benzin")).runtime_data
    ma = dt_util.now().date().isoformat()
    await n.ment("tankolas", {"liter": 40, "osszeg": 23200, "km": 1000})
    await n.ment("tankolas", {"liter": 40, "osszeg": 23200, "km": 500, "datum": "2026-01-01"})
    await n.ment("tankolas", {"liter": 10, "osszeg": 23200, "km": 1100})
    assert [t.get("piac") for t in n.adat["tankolas"]] == [600, None, None]
    hass.states.async_set("sensor.benzin", "650")
    t = n.adat["tankolas"][0]
    await n.ment("tankolas", {**t, "osszeg": 24000, "datum": ma})
    assert n.adat["tankolas"][0]["piac"] == 600


async def test_evzaro(hass, freezer):
    freezer.move_to("2027-01-02 09:00:00+00:00")
    n = (await fel(hass)).runtime_data
    kapott = []

    async def fog(x):
        kapott.append(x)

    n._ertesit = fog
    await n.ment("koltseg", {"kat": "egyeb", "nev": "x", "osszeg": 1000, "datum": "2026-03-01"})
    await n.ment("koltseg", {"kat": "egyeb", "nev": "y", "osszeg": 500, "datum": "2026-12-01"})
    await n.havi_osszefoglalo()
    assert "Az egész év: 1500 Ft" in kapott[0].replace("\u00a0", "").replace("1 500", "1500").replace("1500Ft", "1500 Ft")


async def test_eroforras(hass, hass_storage):
    """A kártya bekerül az erőforrások közé, a többi kártya közben megmarad."""
    hass_storage["lovelace_resources"] = {"version": 1, "minor_version": 1, "key": "lovelace_resources", "data": {"items": [
        {"id": "a", "type": "module", "url": "/hacsfiles/mas.js"}, {"id": "b", "type": "module", "url": f"{KARTYA}?v=0.1"}, {"id": "c", "type": "module", "url": f"{KARTYA}?v=0.2"}]}}
    assert await async_setup_component(hass, "lovelace", {})
    e = await fel(hass)
    r = hass.data["lovelace"].resources
    assert sorted(x["url"] for x in r.async_items()) == [f"{KARTYA}?v={VERZIO}", "/hacsfiles/mas.js"]
    m = await fel(hass)
    assert len(r.async_items()) == 2
    await hass.config_entries.async_remove(e.entry_id)
    assert len(r.async_items()) == 2
    await hass.config_entries.async_remove(m.entry_id)
    assert [x["url"] for x in r.async_items()] == ["/hacsfiles/mas.js"]


async def test_eroforras_yaml(hass):
    """YAML-módban marad a régi betöltés."""
    from homeassistant.components.lovelace import const

    kulcs = "resource_mode" if hasattr(const, "CONF_RESOURCE_MODE") else "mode"
    assert await async_setup_component(hass, "lovelace", {"lovelace": {kulcs: "yaml", "resources": []}})
    await fel(hass)
    assert any(KARTYA in u for u in hass.data["frontend_extra_module_url"].urls)


def test_vegyes_csv():
    r = csvfajl.beolvas("Dátum;Típus;Megnevezés;Km;Liter;Összeg\n2026-01-02;Tankolás;MOL;1000;40;24000\n2026-01-05;Szerviz;Olajcsere;1100;;35000\n2026-01-06;Egyéb;;1100;;\n".encode(), "2026-12-31")
    assert len(r["tankolas"]) == 1 and r["koltseg"] == [{"datum": "2026-01-05", "kat": "szerviz", "nev": "Olajcsere", "osszeg": 35000, "km": 1100}]




def test_urlap_elemek():
    """A HA polyfillje mellett a form.elements nem járható be, ezért a kártya nem használhatja."""
    from pathlib import Path

    js = (Path(csvfajl.__file__).parent / "frontend" / "autonaplo-card.js").read_text("utf-8")
    assert "of f.elements" not in js and "...f.elements" not in js


async def test_nyelv(hass):
    """A választott nyelv minden autóra és a szerver szövegeire is érvényes, újratöltés után is."""
    a, b = await fel(hass), await fel(hass)
    await a.runtime_data.ment("nyelv", {"nyelv": "de"})
    for e in (a, b):
        assert e.runtime_data.auto["nyelv"] == "de" and e.runtime_data.t("Parkolás") == "Parken"
    assert await hass.config_entries.async_reload(a.entry_id)
    c = await fel(hass)
    assert a.runtime_data.t("Parkolás") == c.runtime_data.t("Parkolás") == "Parken"
    await a.runtime_data.ment("nyelv", {"nyelv": ""})
    assert c.runtime_data.auto["nyelv"] is None and c.runtime_data.t("Parkolás") == "Parkolás"


def test_lista_forditva():
    """A szezonális lista minden tétele megvan minden nyelven."""
    from custom_components.autonaplo.const import SZEZON
    from custom_components.autonaplo.nyelv import NYELVEK, betolt

    for ny in NYELVEK:
        assert not [b for t in SZEZON.values() for _, b in t if b not in betolt(ny)]


OLAJFOLT = """---VEHICLES---
id,make,model,year,licensePlate,vin,mileage,attributes
1,Teszt,Kombi,2005,X,,3000,"[{""cimke"":""Tompított izzó"",""ertek"":""H7""},{""cimke"":""Gumiméret"",""ertek"":""195/65R15""}]"
3,Proba,Motor,0,Y,,900,
---SERVICES---
id,vehicleId,description,date,mileage,cost,laborCost,partsCost,fixedCost,totalCost,note,cloudId
1,1,Tankolás (40.08 liter) - Tele,2026-06-17T05:29:00.000,2000,24000.0,24000.0,0.0,0.0,24000.0,Vár - MOL · Teletank,
2,1,Tankolás (20.00 liter),2026-06-20T05:29:00.000,2300,12000.0,0.0,0.0,0.0,0.0,Résztankolás,
3,1,Tankolás (39.87 liter) - Tele - Benzin 95,2026-07-03T18:14:55.878400,3000,22647.0,0.0,0.0,0.0,0.0,MOL - Vár,
4,1,Olajcsere,2026-07-04T00:00:00.000,3000,30000.0,10000.0,20000.0,0.0,30000.0,,
5,1,Emlékeztető alap: Olajcsere,2026-07-04T00:00:00.000,3000,0.0,0.0,0.0,0.0,0.0,,
6,1,Műszaki vizsga,2026-07-05T00:00:00.000,3000,25000.0,25000.0,0.0,0.0,25000.0,,
7,3,Tankolás (8.00 liter) - Tele,2026-07-05T00:00:00.000,900,5000.0,0.0,0.0,0.0,0.0,Teletank,
""".encode()


def test_olajfolt():
    r = csvfajl.beolvas(OLAJFOLT, "2026-12-31", "HUF", "Kombi")
    assert r["forras"] == "Olajfolt" and r["jarmu"] == "1" and [a["db"] for a in r["autok"]] == [6, 1]
    assert [(t["liter"], t["tele"], t["kut"]) for t in r["tankolas"]] == [(40.08, True, "MOL, Vár"), (20, False, ""), (39.87, True, "MOL, Vár")]
    assert [(k["nev"], k["kat"], len(k.get("tetelek", []))) for k in r["koltseg"]] == [("Olajcsere", "szerviz", 2), ("Műszaki vizsga", "egyeb", 0)]
    assert r["adatlap"] == {"tompitott": "H7", "megj": "Gumiméret: 195/65R15"}
    assert csvfajl.beolvas(OLAJFOLT, "2026-12-31", "HUF", "Kombi", "3")["tankolas"][0]["liter"] == 8


async def test_olajfolt_felvetel(hass):
    n = (await fel(hass)).runtime_data
    await n.ment("adatlap", {"tompitott": "H4"})
    be = csvfajl.beolvas(OLAJFOLT, "2026-12-31")
    assert n.importal(be, False)["adatlap"] == 1 and not n.adat["tankolas"]
    n.importal(be, True)
    assert n.auto["adatlap"] == {"tompitott": "H4", "megj": "Gumiméret: 195/65R15"} and len(n.adat["tankolas"]) == 3
    assert n.importal(be, False)["tankolas"] == 0
    await n.torol("import", "")
    assert n.auto["adatlap"] == {"tompitott": "H4"} and not n.adat["tankolas"]


def test_km_akkor():
    from custom_components.autonaplo.logika import km_akkor

    a = {"tankolas": [{"datum": "2026-10-08", "km": 1000}, {"datum": "2026-10-18", "km": 1500}], "koltseg": [{"datum": "2026-10-10", "km": 9000}]}
    assert km_akkor(a, "2026-10-13", "2026-12-29", 5000) == 1250  # az elírt 9000 nem zavar
    assert km_akkor(a, "2026-10-18", "2026-12-29", 5000) == 1500
    assert km_akkor(a, "2026-10-01", "2026-12-29", 5000) is None
    assert km_akkor(a, "2026-12-29", "2026-12-29", 5000) == 5000
    assert km_akkor({}, "2026-10-01", "2026-12-29", None) is None


async def test_gumi_utolag(hass, freezer):
    """Régebben felkerült gumi: a dátumból számolt km-től megy, és utólag javítható."""
    freezer.move_to("2026-12-29 12:00:00+00:00")
    n = (await fel(hass)).runtime_data
    for d, km in (("2026-10-08", 1000), ("2026-10-18", 1500), ("2026-12-15", 4500)):
        await n.ment("tankolas", {"liter": 40, "osszeg": 24000, "km": km, "datum": d})
    await n.ment("gumi", {"nev": "Téli", "evszak": "teli", "fent": True, "km_eddig": 3000})  # a régi hiba: mától számol
    g = n.osszes()["gumi"]
    assert g["szettek"][0]["szezon_km"] == 0 and g["szettek"][0]["km_ossz"] == 3000
    azon = g["szettek"][0]["id"]
    await n.ment("gumi", {"id": azon, "nev": "Téli", "evszak": "teli", "fent_datum": "2026-10-13", "fent_km": "", "km_eddig": ""})
    g = n.osszes()["gumi"]
    assert (g["fent_km"], g["fent_becsult"], g["szettek"][0]["szezon_km"], g["szettek"][0]["km_ossz"]) == (1250, True, 3250, 3250)
    await n.ment("gumi", {"id": azon, "nev": "Téli", "evszak": "teli", "fent_datum": "2026-10-13", "fent_km": 1300, "km_eddig": 100})
    g = n.osszes()["gumi"]
    assert (g["fent_km"], g["fent_becsult"], g["szettek"][0]["km_ossz"]) == (1300, False, 3300)
    # csere a szerviznaplóból, két héttel korábbi dátummal
    await n.ment("gumi", {"nev": "Nyári", "evszak": "nyari"})
    ny = n.adat["gumi"]["szettek"][1]["id"]
    await n.ment("koltseg", {"kat": "szerviz", "nev": "Gumizás", "osszeg": 9000, "datum": "2026-12-15", "szett": ny})
    s = {x["id"]: x for x in n.osszes()["gumi"]["szettek"]}
    assert s[ny]["fent"] and s[azon]["km_ossz"] == 100 + 4500 - 1300 and len(n.adat["koltseg"]) == 1
    await n.gumicsere(azon, {"datum": "2026-12-15", "km": ""})
    assert n.adat["gumi"]["fent"] == azon and n.adat["gumi"]["fent_km"] == 4500


async def test_sajat_kep(hass, hass_client):
    """Átlátszó kép is feltölthető, újratöltés után megmarad, a régi fájl törlődik."""
    from custom_components.autonaplo.kepek import mappa

    assert await async_setup_component(hass, "http", {})
    e = await fel(hass)
    n, c = e.runtime_data, await hass_client()
    png, webp = b"\x89PNG\r\n\x1a\n" + b"0" * 20, b"RIFF0000WEBP" + b"0" * 20
    ids = []
    for adat, tip in ((png, "image/png"), (webp, "image/webp"), (b"\xff\xd8\xff" + b"0" * 20, "image/jpeg")):
        r = await c.post(f"/api/autonaplo/{e.entry_id}/kep/auto", data=adat)
        assert r.status == 200
        ids.append((await r.json())["kep"])
        await n.ment("auto", {"kep": ids[-1]})
        v = await c.get(f"/api/autonaplo/{e.entry_id}/foto/{ids[-1]}")
        assert v.status == 200 and v.headers["Content-Type"] == tip
    assert (await c.post(f"/api/autonaplo/{e.entry_id}/kep/auto", data=b"<svg onload=x>")).status == 400
    assert (await c.post(f"/api/autonaplo/{e.entry_id}/kep/blokk", data=png)).status == 400
    assert [f.stem for f in mappa(hass, e.entry_id).glob("*.jpg")] == [ids[-1]]
    assert await hass.config_entries.async_reload(e.entry_id)
    n = e.runtime_data
    assert n.auto["kep"] == ids[-1] and (mappa(hass, e.entry_id) / f"{ids[-1]}.jpg").is_file()
    await n.ment("auto", {"kep": "", "nav_ut": False})
    assert n.auto["kep"] is None and n.osszes()["auto"]["nav_ut"] is False and not list(mappa(hass, e.entry_id).glob("*.jpg"))
