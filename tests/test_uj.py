import io
from datetime import timedelta
from pathlib import Path
from PIL import Image
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service
from custom_components.autonaplo import logika as L
from custom_components.autonaplo.kepek import mappa
from .test_ha import fel
def jpg():
    b=io.BytesIO(); Image.new("RGB",(60,60),"white").save(b,"JPEG"); return b.getvalue()
def test_km():
    assert L.km_kepbol(["245 812 km","132.4"],245300)==245812 and L.km_kepbol(["2458l2","17:42"],245300) is None and L.km_kepbol(["24581"],245300) is None and L.km_kepbol(["245812"],None)==245812
async def test_foto(hass,hass_client,aioclient_mock,tmp_path):
    hass.config.config_dir=str(tmp_path); e=await fel(hass); n=e.runtime_data; c=await hass_client()
    aioclient_mock.post("http://local-autonaplo-ocr:8099/olvas",json={"sorok":["OMV HUNGÁRIA KFT.","MAXXMOTION 95","41,32 L x 589,9 Ft/L","C00 24 375 Ft","KÁVÉ 890 Ft","ÖSSZESEN: 25 265 Ft","2026.12.27. 17:42"]})
    r=await c.post(f"/api/autonaplo/{e.entry_id}/kep/blokk",data=jpg()); j=await r.json(); print(j)
    assert (j["kut"],j["liter"],j["egysegar"],j["osszeg"],j["datum"],j["biztos"])==("OMV",41.32,589.9,24375,"2026-12-27",True)
    await n.ment("tankolas",{"liter":41.32,"osszeg":24375,"km":1000,"kep":j["kep"]}); assert n.adat["tankolas"][0]["kep"]==j["kep"]
    g=await c.get(f"/api/autonaplo/{e.entry_id}/foto/{j['kep']}"); assert g.status==200 and (await g.read())[:3]==b"\xff\xd8\xff"
    assert (await c.get(f"/api/autonaplo/{e.entry_id}/foto/..%2F..%2Fsecrets")).status in (400,404)
    assert (await c.post(f"/api/autonaplo/{e.entry_id}/kep/blokk",data=b"<svg>")).status==400
    r=await (await c.post(f"/api/autonaplo/{e.entry_id}/kep/szamla",data=jpg())).json(); f=mappa(hass,e.entry_id)/f"{r['kep']}.jpg"; assert f.exists()
    await hass.config_entries.async_reload(e.entry_id); assert not f.exists() and (mappa(hass,e.entry_id)/f"{j['kep']}.jpg").exists()
    await hass.config_entries.async_remove(e.entry_id); await hass.async_block_till_done(); assert not mappa(hass,e.entry_id).exists()
async def test_belepes_nelkul(hass,hass_client_no_auth):
    e=await fel(hass); c=await hass_client_no_auth()
    for u in ("szerviztortenet.pdf","foto/0123456789ab"): assert (await c.get(f"/api/autonaplo/{e.entry_id}/{u}")).status==401
    assert (await c.post(f"/api/autonaplo/{e.entry_id}/kep/blokk",data=jpg())).status==401
async def test_nincs_olvaso(hass,hass_client,aioclient_mock,tmp_path):
    import aiohttp
    hass.config.config_dir=str(tmp_path); e=await fel(hass); c=await hass_client()
    for h in ("local","d11284a9"): aioclient_mock.post(f"http://{h}-autonaplo-ocr:8099/olvas",exc=aiohttp.ClientConnectionError)
    j=await (await c.post(f"/api/autonaplo/{e.entry_id}/kep/blokk",data=jpg())).json(); assert "blokkolvasó" in j["hiba"] and j["kep"]
async def test_pdf(hass,hass_client):
    e=await fel(hass); n=e.runtime_data; c=await hass_client()
    for i in range(45): await n.ment("koltseg",{"kat":"szerviz","nev":["Olajcsere és szűrők","Időszakos szerviz, őrlő hang 🚗","Hosszú megnevezés "+"árvíztűrő tükörfúrógép "*2][i%3],"osszeg":30000+i*1000,"km":200000-i*1000,"datum":f"{2026-i//10}-0{1+i%9}-12"})
    await n.ment("oraallas",{"km":248960,"datum":"2026-12-20"}); await n.ment("gumi",{"nev":"Téli szett","evszak":"teli","be":"6,2".replace(",","."),"je":6.1,"bh":7,"jh":6.9,"fent":True,"meret":"195/65 R15"})
    r=await c.get(f"/api/autonaplo/{e.entry_id}/szerviztortenet.pdf"); b=await r.read(); assert r.status==200 and b[:4]==b"%PDF"; Path("/home/claude/promo/minta.pdf").write_bytes(b)
    assert (await c.get(f"/api/autonaplo/{e.entry_id}/szerviztortenet.pdf?koltseg=0")).status==200
async def test_gumi(hass):
    e=await fel(hass); n=e.runtime_data; await n.ment("oraallas",{"km":10000,"datum":"2026-01-01"})
    await n.ment("gumi",{"nev":"Téli","evszak":"teli","be":3.8,"fent":True}); await n.ment("gumi",{"nev":"Nyári","evszak":"nyari"})
    await n.ment("oraallas",{"km":12000,"datum":"2026-02-01"}); g=n.osszes()["gumi"]["szettek"]; assert g[0]["szezon_km"]==2000 and g[0]["csere"]
    await n.gumicsere(g[1]["id"],{"km":13000,"osszeg":12000,"hol":"Garázs","datum":"2026-04-01"}); g=n.osszes()["gumi"]["szettek"]
    assert g[0]["nev"]=="Nyári" and g[0]["szezon_km"]==0 and g[1]["km_ossz"]==3000 and g[1]["hol"]=="Garázs" and n.adat["koltseg"][0]["osszeg"]==12000
async def test_parkolas(hass,freezer):
    h=async_mock_service(hass,"notify","mobil"); e=await fel(hass,koveto="device_tracker.tel",ertesites="notify.mobil"); n=e.runtime_data
    await n.ut_indul(47.5,19.0); assert n.adat["parkolas"] is None; freezer.tick(900); await n.ut_vege(47.55,19.05); p=n.adat["parkolas"]; assert (p["lat"],p["lon"])==(47.55,19.05)
    await n.parkolo_ido(60); await n._parkolo_or(); assert not h; freezer.tick(timedelta(minutes=52)); await n._parkolo_or(); await n._parkolo_or(); assert len(h)==1 and "8 perc" in h[0].data["message"]
    await n.ut_indul(); assert n.adat["parkolas"] is None
def test_dij():
    from datetime import datetime,timezone as tz
    z={"dij":600,"tol":8,"ig":18,"hetvege":False}; d=lambda n,h,m=0:datetime(2026,12,n,h,m,tzinfo=tz.utc)
    assert L.parkolas_dij(d(28,9),d(28,10,30),z)==900 and L.parkolas_dij(d(28,17),d(28,20),z)==600 and L.parkolas_dij(d(26,9),d(26,12),z)==0 and L.parkolas_dij(d(28,17),d(29,9),z)==1200
def test_level():
    f=L.parkolas_levelbol
    assert f("Parkolás vége\nZóna: 1234 Időtartam: 1 óra 12 perc\nFizetendő összeg: 1 240 Ft")==1240 and f("Sikeres parkolás. Díj: 600 Ft, kényelmi díj: 60 Ft, összesen 660 Ft")==660
    assert f("Akció! 5 000 Ft kedvezmény a cipőkre")is None and f("Parkolási hírek: 600 Ft vagy 900 Ft lehet")is None and f("Parkolás elindítva a 1234 zónában")is None
def test_html_level():
    assert L.parkolas_levelbol("<style>p{margin:600px}</style><p>Parkol&aacute;s v&eacute;ge</p><td>&Ouml;sszesen:</td><td><b style='x:12'>1&nbsp;240 Ft</b></td>")==1240
async def test_fizetos(hass,freezer):
    await hass.config.async_set_time_zone("Europe/Budapest"); freezer.move_to("2026-12-28 09:00:00+01:00"); h=async_mock_service(hass,"notify","mobil")
    e=await fel(hass,koveto="device_tracker.tel",ertesites="notify.mobil"); n=e.runtime_data
    await n.parkol(47.5,19.0); await n.ment("pzona",{"nev":"Iroda","dij":600,"tol":8,"ig":18}); freezer.tick(7200); await n.ut_indul(47.5,19.0)
    k=n.adat["koltseg"]; assert k[0]["osszeg"]==1200 and k[0]["becsult"] and n.adat["parkolas"] is None and n.osszes()["havi"]["2026-12"]["parkolas"]==1200
    lev={"subject":"Parkolás vége","text":"Fizetett összeg: 1 260 Ft","sender":"a@b","headers":{"Message-ID":("x",)}}
    hass.bus.async_fire("imap_content",lev); hass.bus.async_fire("imap_content",lev); await hass.async_block_till_done(); assert len(k)==1 and k[0]["osszeg"]==1260 and "becsult" not in k[0]
    freezer.tick(900); await n.ut_vege(47.5005,19.0); await hass.async_block_till_done(); assert n.adat["parkolas"]["zona"]=="Iroda" and any("fizetős" in x.data["message"] for x in h)
    await n.parkolo_fizet({"osszeg":900,"perc":90}); assert n.adat["parkolas"]["lejar"]; freezer.tick(7200); await n.ut_indul(47.5,19.0); assert [x["osszeg"] for x in n.adat["koltseg"]]==[1260,900]
def test_valodi_omv():
    from custom_components.autonaplo.blokk import ertelmez
    r=ertelmez(["OMV H2036","NYUGTA","B40 MizoNatJogh150G, 4032013 305","C22 Coca-Cola1,75L, 22021000 879","C27 ×6 0MV Super 95 #NB#","41,26 L * 644 Ft/L 26 571","OSSZESEN: 30 557 Ft","TELJES EUR: 94,02 €","2026.10.2318:47:16"])
    assert (r["kut"],r["uzemanyag"],r["liter"],r["egysegar"],r["osszeg"],r["datum"],r["ido"],r["biztos"])==("OMV","Benzin",41.26,644,26571,"2026-10-23","18:47",True)
