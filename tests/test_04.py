import json,re
from base64 import b64encode
from datetime import timedelta
from pathlib import Path
import pytest
from homeassistant.core import SupportsResponse
from homeassistant.util import dt as dt_util
from .kozos import async_mock_service
from custom_components.autonaplo import logika as L
from custom_components.autonaplo.kepek import pdf_szoveg
from custom_components.autonaplo.nyelv import NYELVEK, betolt
from .test_ha import fel
# kitalált vevő, valódi számla szerkezete
SZAMLA=["E.ON MyEnergy Kft.","Számla sorszáma: 1100000000","Számla kelte: 2026.10.24","Teljesítés ideje: 2026.10.24","Fizetendő összeg:","0","HUF","E-mail: info.driveon@eon.hu","Tétel megnevezés Mennyiség ÁFA% Nettó érték (HUF) ÁFA összeg (HUF) Bruttó érték (HUF)",
 "E-mob szolgáltatás (kWh) eseti 15,121 kWh 27 3.560 961 4.521","Tranzakció összesen 6126973 4.521","Számla összesen: 27 3.560 961 4.521","Fizetendő összesen 0","301182033 Minta út 2","E-mob szolgáltatás (kWh) eseti 15,121 kWh 235,4331 1 kWh 3.560"]
def pdf():
    from fpdf import FPDF
    p=FPDF(); p.add_page(); p.add_font("L","",str(Path(__file__).parent.parent/"custom_components/autonaplo/betuk/LiberationSans-Regular.ttf")); p.set_font("L",size=9)
    for s in SZAMLA: p.cell(0,6,s,new_x="LMARGIN",new_y="NEXT")
    return bytes(p.output())
def test_szamla():
    j={"liter":15.12,"osszeg":4521,"kut":"E.ON","datum":"2026-10-24"}
    assert L.toltes_levelbol("\n".join(SZAMLA))==j and L.toltes_levelbol(pdf_szoveg(pdf()))==j
    f=L.toltes_levelbol
    assert f("\n".join(SZAMLA).replace("3.560","3 560").replace("4.521","4 521"))==j
    assert f("Köszönjük a töltést! IONITY 32,5 kWh, 319 Ft/kWh. Fizetett összeg: 10 368 Ft")["osszeg"]==10368
    r=f("Ihr Ladevorgang: 41,20 kWh à 0,59 €/kWh. Gesamtbetrag 24,31 €"); assert (r["liter"],r["osszeg"])==(41.2,24.31)
    assert f("EDRI számla. Töltés: 22,4 kWh 249 Ft/kWh Összesen: 5 578 Ft")["kut"]=="EDRI"
    # gyűjtőszámla több töltéssel: inkább semmit, mint rosszat
    assert f("Mobiliti töltés 12,5 kWh 199 Ft/kWh 2 488 Ft, töltés 20,1 kWh 249 Ft/kWh 5 005 Ft. Összesen 7 493 Ft") is None
    assert f("Töltsd le az appot! 5000 Ft kedvezmény") is None and f("Villanyszámla: 250 kWh fogyasztás") is None and f("Töltés elindult, 22 kW") is None
async def test_ev(hass,hass_client,freezer):
    h=async_mock_service(hass,"notify","mobil"); e=await fel(hass,ertesites="notify.mobil",tolto_szenzor="sensor.toltes",km_szenzor="sensor.km"); n=e.runtime_data; c=await hass_client()
    await n.ment("auto",{"hajtas":"elektromos","otthoni_ar":70})
    for i,(k,w) in enumerate(((10000,30),(10200,36),(10400,34))): await n.ment("toltes",{"liter":w,"km":k,"datum":f"2026-05-0{i+1}"})
    o=n.osszes(); assert o["atlag"]==17.5 and o["tankolas"][0]["osszeg"]==2380 and o["ft_km"]==12.25 and o["havi"]["2026-05"]["km"]==400 and o["hatotav"] is None
    r=await (await c.post(f"/api/autonaplo/{e.entry_id}/kep/toltes",data=pdf())).json(); assert r["osszeg"]==4521
    # fali töltő
    hass.states.async_set("sensor.km","10555",{"unit_of_measurement":"km"}); hass.states.async_set("sensor.toltes","unavailable"); hass.states.async_set("sensor.toltes","500.0",{"unit_of_measurement":"kWh"}); await hass.async_block_till_done()
    for x in (505,512.4,518.4): freezer.tick(1200); hass.states.async_set("sensor.toltes",str(x),{"unit_of_measurement":"kWh"}); await hass.async_block_till_done()
    await n._toltes_or(); assert len(n.adat["toltes"])==3
    freezer.tick(46*60); await n._toltes_or(); t=n.adat["toltes"][-1]; assert (t["liter"],t["osszeg"],t["km"],t["kut"])==(18.4,1288,10555,"Otthon") and "18,4 kWh" in h[-1].data["message"]
    await n._toltes_or(); assert len(n.adat["toltes"])==4 and n.osszes()["km"]==10555
async def test_level_pdf(hass):
    h=async_mock_service(hass,"notify","mobil"); e=await fel(hass,ertesites="notify.mobil"); n=e.runtime_data; hiv=[]
    async def fp(call): hiv.append(dict(call.data)); return {"part_data":b64encode(pdf()).decode(),"content_type":"application/pdf","content_transfer_encoding":"base64"}
    hass.services.async_register("imap","fetch_part",fp,supports_response=SupportsResponse.ONLY)
    lev={"entry_id":"x","uid":"12","subject":"drivE.ON számla","text":"Csatoltan küldjük számláját.","sender":"info.driveon@eon.hu","headers":{"Message-ID":("a",)},"parts":{"0":{"content_type":"text/plain"},"1":{"content_type":"application/pdf","filename":"szamla.pdf"}}}
    hass.bus.async_fire("imap_content",lev); await hass.async_block_till_done(); assert not hiv
    await n.ment("auto",{"hajtas":"hibrid"})
    for _ in range(2): hass.bus.async_fire("imap_content",lev); await hass.async_block_till_done()
    assert hiv[0]=={"entry":"x","uid":"12","part":"1"} and len(n.adat["toltes"])==1; t=n.adat["toltes"][0]; assert (t["liter"],t["osszeg"],t["datum"],t["kut"],t["tele"])==(15.12,4521,"2026-10-24","E.ON",False)
    hass.bus.async_fire("imap_content",{**lev,"subject":"Hírlevél","sender":"a@b","text":"szia","headers":{"Message-ID":("b",)}}); await hass.async_block_till_done(); assert len(hiv)==2
async def test_havi_es_figyelo(hass,freezer):
    freezer.move_to("2026-12-01 09:00:00+01:00"); await hass.config.async_set_time_zone("Europe/Budapest"); h=async_mock_service(hass,"notify","mobil"); e=await fel(hass,ertesites="notify.mobil",ar_szenzor="sensor.ar"); n=e.runtime_data
    km=100000
    for i in range(12):
        km+=600; await n.ment("tankolas",{"liter":42 if i<9 else 51,"osszeg":25000,"km":km,"datum":(dt_util.now().date()-timedelta(days=(12-i)*7)).isoformat()})
    await n.ment("koltseg",{"kat":"szerviz","nev":"Olaj","osszeg":42000,"datum":"2026-11-10"}); hass.states.async_set("sensor.ar","612.4",{"valtozas":8})
    await n._reggel(None); await n._reggel(None); m=[x.data["message"] for x in h]; print(m)
    assert len(m)==2 and "2026. 11.:" in m[0] and "Szerviz: 42 000 Ft" in m[0] and "több" in m[0] and "21%-kal" in m[1]
    await n.ment("auto",{"tartaly":50}); assert n.osszes()["hatotav"]["teljes"]>600
    await n.ment("ut",{"tav":630,"datum":"2026-12-01","ido":"08:00"}); await n.keves_uzemanyag(); await n.keves_uzemanyag(); assert len(h)==3 and "612,4 Ft/l" in h[2].data["message"] and "8,0 Ft drágulás" in h[2].data["message"]
    await n.ment("auto",{"ertesit":{"havi":False}}); assert n.osszes()["ertesit"]=={"havi":False,"keves":True,"fogy":True}
async def test_euro(hass,hass_client):
    e=await fel(hass,ny="de",pn="EUR"); n=e.runtime_data; c=await hass_client()
    for k in (1000,1600): await n.ment("tankolas",{"liter":40.5,"osszeg":67.15,"km":k,"datum":"2026-05-01"})
    o=n.osszes(); assert o["tankolas"][0]["ar"]==1.658 and o["tankolas"][0]["osszeg"]==67.15 and o["ft_km"]==0.1119 and o["havi"]["2026-05"]["uzemanyag"]==134.3
    s={x.entity_id:x for x in hass.states.async_all("sensor")}; assert any(x.attributes.get("unit_of_measurement")=="€/km" for x in s.values())
    with pytest.raises(Exception) as h: await n.ment("tankolas",{"liter":"","osszeg":1})
    assert n.t(h.value.kulcs,*map(n.t,h.value.ertek))=="Fehlt: Liter."
    await n.ment("koltseg",{"kat":"szerviz","nev":"Ölwechsel ș ț ő đ","osszeg":89.9}); t=pdf_szoveg(await (await c.get(f"/api/autonaplo/{e.entry_id}/szerviztortenet.pdf")).read()); assert "Servicehistorie" in t and "89,90 €" in t and "ș ț ő đ" in t
def test_szotarak():
    alap=betolt("en")
    for ny in NYELVEK:
        d=betolt(ny); assert d.keys()==alap.keys() and all(v.strip() for v in d.values()) and not any("|" in v for v in d.values())
        for k,v in d.items(): assert sorted(re.findall(r"\{\d\}",k))==sorted(re.findall(r"\{\d\}",v)),k
    assert betolt("fr")==alap and betolt("hu")=={}
async def test_ev_import_export(hass,hass_client):
    from custom_components.autonaplo import csvfajl as C
    from .test_03 import FUELIO
    e=await fel(hass); n=e.runtime_data; c=await hass_client(); u=f"/api/autonaplo/{e.entry_id}/"; await n.ment("auto",{"hajtas":"elektromos"})
    j=await (await c.post(u+"import?ment=1",data=FUELIO.encode())).json(); assert j["kwh"] and j["tankolas"]==4 and len(n.adat["toltes"])==4 and not n.adat["tankolas"]
    b=C.beolvas(await (await c.get(u+"export.csv")).read(),"2026-12-29"); assert b["kwh"] and len(b["tankolas"])==4 and n.importal(b,False)["volt"]==6
    await n.torol("import",""); assert not n.adat["toltes"] and not n.adat["koltseg"]
SIMPLE="""Kedves Felhasználó!
A Simple alkalmazásban az alábbi parkolásod befejeződött.
Zóna:
3081 (Bp. VIII. ker. 1. zóna) - 800 Ft/ó
Rendszám:
(H) AAA111
Időtartam:
2026.12.22 09:50 - 2026.12.22 11:05
NMFR Azonosító:
ABCD1234EF
Ár:
1013 Ft
Bizonylatszám:
2026/10000000
Szolgáltatási díj:
69 Ft
Összesen:
1082 Ft"""
async def test_simple(hass):
    assert L.parkolas_levelbol("Parkolás bizonylat\n"+SIMPLE)==1082 and L.parkolas_adatok(SIMPLE)=={"zona":"Bp. VIII. ker. 1. zóna","rendszam":"AAA111","datum":"2026-12-22"}
    assert L.parkolas_levelbol("Parkolj a LETSGO kuponkóddal! 7 nap parkolás összesen 11 042 Ft. Foglalj online") is None
    e=await fel(hass); n=e.runtime_data; html="<table>"+"".join(f"<tr><td>{x}</td></tr>" for x in SIMPLE.split("\n"))+"</table>"
    lev=lambda t,i:hass.bus.async_fire("imap_content",{"subject":"Parkolás bizonylat","text":t,"sender":"ugyfelszolgalat@simple.hu","headers":{"Message-ID":(i,)}})
    lev(html,"1"); lev(html,"1"); lev(SIMPLE.replace("AAA111","BBB222"),"2"); await hass.async_block_till_done()
    assert [(k["nev"],k["osszeg"],k["datum"],k["kat"]) for k in n.adat["koltseg"]]==[("Parkolás: Bp. VIII. ker. 1. zóna",1082,"2026-12-22","parkolas")]
async def test_fuzet(hass):
    from custom_components.autonaplo import csvfajl as C
    e=await fel(hass); n=e.runtime_data; b=C.beolvas("Dátum;Kilométeróra;Liter\n2026.01.05.;100000;40\n2026.02.05.;100500;35\n2026.03.05.;101000;37,5\n".encode(),"2026-12-29"); n.importal(b,True)
    o=n.osszes(); assert o["atlag"]==7.25 and o["ft_km"] is None and o["tankolas"][0]["tav"]==500
    await n.ment("tankolas",{"liter":35,"osszeg":"","km":101500,"datum":"2026-04-05"}); await n.ment("tankolas",{"liter":35,"osszeg":21000,"km":102000,"datum":"2026-05-05"})
    o=n.osszes(); assert o["ft_km"]==42 and o["atlag"]==7.12 and n._ut_ar(100)==4272
MOBILITI="""Értesitések
Sikeres fizetés
20377 számú töltő 2 csatlakozóján 2026.11.30.
12:06:48-kor leállított töltésed után. Összeg:
6052 Ft. Töltési idő: 1:28:35. Felvett energia: 24,21
kWh. Köszönjük, hogy minket választottál! Mobiliti
Töltésed elindult!
árazása: 250 Ft/kWh. Jó töltést!
Sikeres fizetés
20024 számú töltő B csatlakozóján 2026.11.27.
06:11:53-kor leállított töltésed után. Összeg:
4828 Ft. Töltési idő: 0:58:06. Felvett energia: 19,31
kWh. Köszönjük, hogy minket választottál! Mobiliti"""
PARKL="""4 ELEKTROMOS ×
TÖLTÉS
IKEA SOROKSÁR
Töltő 1302
Jármú Autó (AAAA111)
Töltés kezdete 2026.02.15.10:19
Töltés ideje 02:02:35
Felvett energia 13.87 kWh
Nyugta sorszáma 1234567
Töltés díja 2 641 Ft
Kényelmi díj 95 Ft
Összesen 2 736 Ft"""
async def test_mobiliti_parkl(hass):
    l=L.toltes_lista(MOBILITI); assert [(x["liter"],x["osszeg"],x["datum"]) for x in l]==[(24.21,6052,"2026-11-30"),(19.31,4828,"2026-11-27")]
    assert len(L.toltes_lista(MOBILITI.replace("19,31","19")))==1 and L.toltes_levelbol(PARKL)=={"liter":13.87,"osszeg":2736,"kut":"IKEA SOROKSÁR","datum":"2026-02-15"}
    e=await fel(hass,ertesites_szenzor="sensor.tel_last_notification"); n=e.runtime_data; await n.ment("auto",{"hajtas":"elektromos"})
    egy="\n".join(MOBILITI.split("\n")[2:6])
    for x in ("0",egy[:200],"Szia, mikor jössz?",egy[:200]): hass.states.async_set("sensor.tel_last_notification",x,{"android.title":"Sikeres fizetés","android.text":x if x==x[:50] else egy,"package":"hu.mobiliti"}); await hass.async_block_till_done()
    assert [(t["liter"],t["osszeg"],t["datum"],t["kut"]) for t in n.adat["toltes"]]==[(24.21,6052,"2026-11-30","Mobiliti")]
    await n.ment("toltesek",{"lista":l}); await n.ment("toltesek",{"lista":l}); assert len(n.adat["toltes"])==2
EONAPP="""Töltési előzmény
E.ON Drive - ALDI Minta 2
Töltés díja
4 521 Ft
Leadott energia
15,1 kWh
Töltési idő
00:27:00
Töltés időpontja
2026. 10. 24. 16:01
A töltésről készült számlát e-mailben továbbítjuk.
Fizetési tranzakció azonosító: 2610240000000000"""
async def test_eon_app(hass):
    t=L.toltes_levelbol(EONAPP); assert t=={"liter":15.1,"osszeg":4521,"kut":"E.ON","datum":"2026-10-24"}
    assert L.toltes_levelbol("Töltés 5 kWh ajándék! Nyerj 500 000 Ft-ot") is None
    e=await fel(hass); n=e.runtime_data; await n.ment("auto",{"hajtas":"elektromos"}); sz=L.toltes_levelbol("\n".join(SZAMLA))
    for x in (t,sz): n._toltes_levelbol(x,x["datum"],True)
    assert len(n.adat["toltes"])==1 and n.adat["toltes"][0]["osszeg"]==4521
    n.adat["toltes"].clear()
    for x in (sz,t): n._toltes_levelbol(x,x["datum"],True)
    assert len(n.adat["toltes"])==1 and n.adat["toltes"][0]["liter"]==15.12
ORLEN="""ORLEN HUNGARY KFT.
NYUGTA
1 48,22 I X 574 Ft 27 678 C00
EFECTA 95 #NB#
[KUTOSZLOP 6] -482e C00
ENGEDMÉNY
ORLEN TELI SZELVEDOMOSO NANO P -25C 3L 62924
3 599 C0O
ENGEDMÉNY -720e C00
ÖSSZESEN: 30 075 Ft
NYUGTASZAM: 2026.11.26."""
AUCHAN="""MH Benzinkutak Kft.
CIKKSZAM:371852
44,950L 572,00 Ft /L
BEN  NNZNB 25711 COO
TOLTESI HELY:8
ÖSSZESEN: 25 711 Ft
2026.08.16 12:22 76106 001
SMART DIESEL CSAK NALUNK KAPHATÓ"""
def test_orlen_auchan():
    from custom_components.autonaplo.blokk import ertelmez
    e=ertelmez(ORLEN.split("\n")); assert (e["kut"],e["uzemanyag"],e["liter"],e["osszeg"],e["kedvezmeny"],e["biztos"])==("Orlen","Benzin",48.22,27196,482,True)
    # ha a tételek nem adják ki a végösszeget, nem nyúl az árhoz
    r=ertelmez(ORLEN.replace("-720e","-7Z0e").split("\n")); assert r["osszeg"]==27678 and not r["biztos"] and "Kedvezmény" in r["figyelmeztetes"][0]
    # csak az ablakmosóra járt engedmény: a benzin ára marad, figyelmeztetés nélkül
    m=ertelmez(ORLEN.replace("[KUTOSZLOP 6] -482e C00\nENGEDMÉNY\n","").replace("30 075","30 557").split("\n")); assert m["osszeg"]==27678 and m["biztos"] and not m["kedvezmeny"]
    a=ertelmez(AUCHAN.split("\n")); assert (a["kut"],a["uzemanyag"],a["liter"],a["osszeg"],a["kedvezmeny"])==("Auchan",None,44.95,25711,None)
    assert ertelmez(AUCHAN.replace("BEN  NNZNB","BENZIN 95 #NB#").split("\n"))["uzemanyag"]=="Benzin"
MOL="""MOL. Nirt. aital képviselt afacsoport
NYUGTA
6104 G17611100
CIKKSZAN:6
41.270L x 581,00 Ft /L
EVD 95 EENZIN #NB# 23 978 COO
TOLTESI HELY: 3
V: 5 Ft/1 GOID SZINT -206 eC00
OSSZESEN: 23 772.Ft
EJROBAV: 75,47 EUR
ARFOLYAM:315.000 Ft /EUR
JATUM: 2026.12.23. IDO:16:30:00"""
JET="""JET Tankstelle Minta 411km
Tel. Nr.: 01234/56789 6106
24,92 1 # 04 *
Super *€ 43,46*F
1,744 € 11
Sume 43,46
Mastercard € 43,46
20,00 % MWST. F € 7,24
Summe Netto 36,22
XXXXXXXXXXXX0000 02.05.2026 15:06:29
02.05.26 15:06 4 833 0015 079"""
MPETROL="""M.Petrol Kft
*ESZ-95 /E10 ólmozatlan benzin
(TH:2) 18 384 C27
34,05 X 539,90 Ft/liter
ÖSSZESEN: 18 384 Ft
100/TIME: 2026.01.02 13:12:59"""
def test_mol_jet_mpetrol():
    from custom_components.autonaplo.blokk import ertelmez
    k=("kut","uzemanyag","datum","liter","egysegar","osszeg","kedvezmeny","deviza","biztos"); f=lambda s:tuple(ertelmez(s.split("\n"))[x] for x in k)
    assert f(MOL)==("MOL","Benzin","2026-12-23",41.27,581,23772,206,"HUF",True)
    assert f(JET)==("JET","Benzin","2026-05-02",24.92,1.744,43.46,None,"EUR",True)
    assert f(MPETROL)==("M-Petrol","Benzin","2026-01-02",34.05,539.9,18384,None,"HUF",True)
    # olvashatatlan kedvezmény: a kisebb végösszeg elárulja
    r=ertelmez(MOL.replace("-206 eC00","2Q6").split("\n")); assert not r["biztos"] and "Kedvezmény" in r["figyelmeztetes"][0]
    assert not ertelmez(JET.replace("43,46","48,46").split("\n"))["biztos"]
def test_kedvezmeny_formak():
    from custom_components.autonaplo.blokk import ertelmez, ismert_kut
    f=lambda s:(lambda e:(e["kut"],e["uzemanyag"],e["liter"],e["osszeg"],e["kedvezmeny"],e["biztos"]))(ertelmez(s.split("\n")))
    # elöl álló áfakód
    assert f("MINTA CARGO KFT\nNYUGTA\nC27 GAZOLAJ B7/BIO\n26,7 LITER * 743 FT/LITER 19 838\nEC27 ENGEDMÉNY: -3 418\nOSSZESEN: 16 420 FT")==("Minta Cargo","Dízel",26.7,16420,3418,True)
    assert f("MINTA CARGO KFT\nNYUGTA\nC27 ESZ95/E10 ÓLMOZATLAN BENZIN #NB#\n39,32 LITER * 631 FT/LITER 24 811\nEC27 ENGEDMÉNY: -1 416\nCOO COCA-COLA 0,5 L 590\nEO0 DRS VISSZAVÁLTASI DÍJ PET 50\nÖSSZESEN: 24 035 FT")[3:5]==(23395,1416)
    # bolti tétel az üzemanyag előtt, elírt végösszeg
    assert f("ORLEN\nNYUGTA\nASVANYVIZ 2L PET 219 C00\nVISSZAVALTASI DIJ 1 DB 50 E00\n5 48,08 I X 661 Ft\nEFECTA DIESEL 31 781 C00\nENGEDMÉNY -481e C00\nOSZEZSEN: 31 569 Ft")[3:]==(31300,481,True)
    # OMV hatósági ár, olvashatatlan ÖSSZESEN
    assert f("OMV HUNGARIA KFT\nNYUGTA\nC27 ×1 0MV Super 95 #NB#\n37.03 L * 662.9 Ft/L 24 547\neC27 xHATOSAGI AR -2 514\nSESENO 22 033 Ft\nBANKKARTYA 22 033 Ft")[3:]==(22033,2514,True)
    # MOL védett ár és 1 Ft-os tétel
    assert f("MOL Nyrt.\nNYUGTA\n38,850 L* 698,00 Ft /L\nEVO 95 BENZIN #NB# 27 117 C00\nTOLTÉSI HELY: 3\nR:VEDETT AR -4 002 eC00\nCIKKSZAM:262460\nVEDETT AR BENZIN 1 C00\nR:VEDETT AR -1 ec00\nOSSZESEN: 23 115 Ft")[3:]==(23115,4002,True)
    # kerek liter, kis kút neve, Shell jelölés
    assert f("MÁV Személyszállítási Zrt.\nMINTA KÚT\nNYUGTA\nCOO ESZ 95 E10\n40 L * 600 FT 24 000\nÖSSZESEN: 24 000 FT")==("Minta kút","Benzin",40,24000,0 or None,True)
    assert f("SHELL HUNGARY ZRT.\nNYUGTA\nCO0 *01 FS D #NG#\n49,56 L * 659 Ft/1 32 660\nÖSSZESEN: 32 660 Ft")[:2]==("Shell","Dízel")
    assert ismert_kut("Minta Olaj",["OMV","Mínta Olaj"])=="Mínta Olaj" and ismert_kut("Shell",["MOL"])=="Shell" and ismert_kut(None,["MOL"]) is None
def test_kmora():
    s=["160180200","180200","120 240","222333","473.1","km/h"]
    assert L.km_kepbol(s,None)==222333==L.km_kepbol(s,222000) and L.km_kepbol(["160180200","473.1"],None) is None and L.km_kepbol(["240000","556.7"],None)==240000
    import importlib.util
    sp=importlib.util.spec_from_file_location("szerver",Path(__file__).parent.parent/"autonaplo_ocr/szerver.py"); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    v=m.szavaz
    assert v(["23810","238101","238101","238101","23810"])=="238101" and v(["25120","25120","251201"])=="?" and v(["144444","244444","44444"])=="?" and v(["224500","224508","224500"])=="224500"
TESLA="""TESLA Számla
Tesla Hungary Kft
1044 Budapest Számla kelte 2026/12/24
Feltöltés helye
S/N: GF0000000000ZZ- 3/250 kW DC
Esemény dátuma Leírás Egységár (HUF) Mennyiség Adó (%) Összesen (HUF)
2026/12/24 Energiadij 166.163400 /kWh 15.9914 kWh 27 2,657.18
Részösszeg 2,657.18
Adó összesen 717.00
Végösszeg (HUF) 3,374.18
Kód Teljes adóalap (HUF) Adó (%) Adó összege (HUF) Leírás
HUSR 27.00 717.00 ÁFA, helyi általános
2,657.00"""
def test_tesla():
    f=L.toltes_levelbol
    assert f(TESLA)=={"liter":15.99,"osszeg":3374,"kut":"Tesla","datum":"2026-12-24"}
    ket=TESLA.replace("Részösszeg","2026/12/24 Energiadij 100.000000 /kWh 4.0000 kWh 27 400.00\nRészösszeg")
    assert f(ket)["liter"]==19.99
    # elolvasási hiba vagy két külön nap: inkább semmi
    assert f(TESLA.replace("3,374.18","3,874.18")) is None and f(ket.replace("2026/12/24 Energiadij 100","2026/12/20 Energiadij 100")) is None
def test_kmora_mas_autok():
    k=L.km_kepbol
    assert k(["150","16.11.2026","154 km","51051 km","km/h"],None)==51051
    assert k(["7333.0","km","88484","320=","×1000","120"],None)==88484
    assert k(["1/minx1000","96km4/4","95277 km","5187.5 km","Ke 2026-02-17"],None)==95277
    # hosszú távú memória és óraállás egy képen
    assert k(["2992h","48 km/h","143269km","143270 km","1/min×1000"],None)==143270==k(["143269km","143270 km"],143000)
    assert k(["140160","rpm x 1000","234km","028400km"],None)==28400
    # olvashatatlan óra: pontos idő, dátum, rádió nem lehet belőle
    assert k(["I/min x 100","1228","220"],None) is None and k(["24.11.2026","7317926.2","T8470"],None) is None and k(["1094,8 km","160km"],None) is None
