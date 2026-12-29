import io, zipfile
from datetime import date, timedelta
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service
from custom_components.autonaplo import csvfajl as C, logika as L
from custom_components.autonaplo.kepek import mappa
from .test_ha import fel
from .test_uj import jpg
MA="2026-12-29"
FUELIO='''"## Vehicle"
"Name","Description","DistUnit","FuelUnit","ConsumptionUnit","ImportCSVDateFormat"
"Golf","leiras","0","0","0","yyyy-MM-dd"
"## Log"
"Data","Odo (km)","Fuel (litres)","Full","Price (optional)","l/100km (optional)","latitude (optional)","longitude (optional)","City (optional)","Notes (optional)","Missed","TankNumber","FuelType","VolumePrice"
"2026-03-20 08:10","101700","35.0","1","21000.0","7.0","","","MOL","több
soros","0","1","110","600.0"
"2026-03-10 08:10","101200","20.0","1","12000.0","","","","OMV","","1","1","110","600.0"
"2026-02-01 08:10","100500","40.0","1","24000.0","8.0","","","Shell","","0","1","110","600.0"
"2026-01-01 08:10","100000","38.5","1","23100.0","0.0","","","Shell","","0","1","110","600.0"
"## CostCategories"
"CostTypeID","Name","priority","color"
"1","Service","0",""
"5","Parking","0",""
"31","Insurance","0",""
"## Costs"
"CostTitle","Date","Odo","CostTypeID","Notes","Cost","flag","idR","read","RemindOdo","RemindDate","isTemplate","RepeatOdo","RepeatMonths","isIncome","UniqueId"
"Olaj","2026-02-02","100510","1","","42000.0","0","0","1","0","","0","0","0","0","1"
"KGFB","2026-02-03","0","31","","48000.0","0","0","1","0","","0","0","0","0","2"
"Sablon","2026-02-03","0","31","","1.0","0","0","1","0","","1","0","0","0","3"
"Eladás","2026-02-03","0","1","","9.0","0","0","1","0","","0","0","0","1","4"
"## FavStations"
"Name","Date","Cost"
"x","2026-01-01","5"
'''
def test_fuelio():
    r=C.beolvas(FUELIO.encode(),MA); assert r["forras"]=="Fuelio" and len(r["tankolas"])==4 and [(k["kat"],k["osszeg"],k["km"]) for k in r["koltseg"]]==[("szerviz",42000,100510),("biztositas",48000,None)] and not r["figyelmeztetes"]
    f=L.fogyasztas([{"id":i,**t} for i,t in enumerate(r["tankolas"])]); assert [s["fogyasztas"] for s in f["sorok"]]==[None,8.0,None,7.0] and f["atlag"]==7.5
    z=io.BytesIO(); zipfile.ZipFile(z,"w").writestr("vehicle-1-sync.csv",FUELIO) or None
def test_zip():
    z=io.BytesIO()
    with zipfile.ZipFile(z,"w") as h: h.writestr("vehicle-1-sync.csv",FUELIO)
    assert len(C.beolvas(z.getvalue(),MA)["tankolas"])==4
def test_masok():
    sm="Datum;Kilometerstand;Teilstrecke;Menge;Kosten;Währung;Tankart;Reifen;Strecken;Fahrweise;Kraftstoff;Bemerkung;Verbrauch\n28.05.2026;17441;82;33,50;20100,00;HUF;1;1;4;2;6;\"\";4,3\n01.06.2026;17900;459;10,00;6000,00;HUF;2;1;4;2;6;;\n"
    r=C.beolvas(sm.encode("cp1250","replace"),MA); assert r["forras"]=="Spritmonitor" and [(t["datum"],t["liter"],t["osszeg"],t["tele"]) for t in r["tankolas"]]==[("2026-05-28",33.5,20100,True),("2026-06-01",10,6000,False)]
    dr='##Refuelling\n"Odometer (km)","Date","Fuel","Price / L","Total cost","Volume","Filled tank completely","Gas station"\n"100,500","2026-04-05 10:00","Gasoline","600","24,000.00","40","Yes","MOL"\n##Expense\n"Odometer","Date","Total cost","Type of expense"\n"100600","2026-04-06","600","Parking"\n##Income\n"Odometer","Date","Value"\n"1","2026-04-06","600"\n'
    r=C.beolvas(dr.encode(),MA); print(r); t=r["tankolas"][0]; assert (t["km"],t["liter"],t["osszeg"],t["kut"],t["tele"])==(100500,40,24000,"MOL",True) and [(k["kat"],k["osszeg"]) for k in r["koltseg"]]==[("parkolas",600)]
    r=C.beolvas("Dátum;Km óra;Liter;Egységár\n2026.04.05.;100 500;40,5;599,9\n2027.01.01.;1;1;1\n".replace("Km óra","Kilométeróra").encode("cp1250"),MA); t=r["tankolas"][0]; assert (t["km"],t["osszeg"])==(100500,24296) and "Kihagyott" in r["figyelmeztetes"][0][0]
    r=C.beolvas(b"Date,Odo (mi),Fuel (us gallons),Price\n04/25/2026,1000,10,45\n",MA); t=r["tankolas"][0]; assert (t["datum"],t["km"],t["liter"])==("2026-04-25",1609,37.85) and any("pénznem" in x[0] for x in r["figyelmeztetes"])
    assert "sorrend" in C.beolvas(b"Date,Liters,Total\n04/05/2026,30,18000\n",MA)["figyelmeztetes"][0][0]
    for x in (b"",b"\x00\x01\x02",b"PK\x03\x04xx",b"a,b\n1,2\n"):
        try: C.beolvas(x,MA); assert 0,x
        except ValueError: pass
async def test_import_http(hass,hass_client,freezer):
    e=await fel(hass); n=e.runtime_data; c=await hass_client(); u=f"/api/autonaplo/{e.entry_id}/"
    r=await c.post(u+"import",data=FUELIO.encode()); j=await r.json(); assert (j["tankolas"],j["koltseg"],j["volt"],j["atlag"],j["tol"])==(4,2,0,7.5,"2026-01-01") and not n.adat["tankolas"]
    await c.post(u+"import?ment=1",data=FUELIO.encode()); assert len(n.adat["tankolas"])==4 and n.osszes()["atlag"]==7.5
    j=await (await c.post(u+"import?ment=1",data=FUELIO.encode())).json(); assert j["volt"]==6 and len(n.adat["tankolas"])==4
    await n.ment("koltseg",{"kat":"egyeb","nev":'Matrica; "éves"',"osszeg":9500,"datum":"2026-01-10"})
    ki=await (await c.get(u+"export.csv")).read(); b=C.beolvas(ki,MA); assert len(b["tankolas"])==4 and sorted(k["kat"] for k in b["koltseg"])==["biztositas","egyeb","szerviz"] and n.importal(b,False)["volt"]==7
    r=await c.post(u+"import",data=b"hello"); assert r.status==400 and "Nem találtam" in (await r.json())["message"]
    await n.torol("import",""); assert not n.adat["tankolas"] and len(n.adat["koltseg"])==1
async def test_ut_cel(hass,hass_client,freezer):
    await hass.config.async_set_time_zone("Europe/Budapest"); e=await fel(hass); n=e.runtime_data; c=await hass_client()
    for i,(a,b) in enumerate((("Otthon","Ügyfél"),("Ügyfél","Otthon"))): await n.ment("ut",{"tav":20.5,"datum":f"2026-12-0{i+1}","ido":"08:15","perc":30,"honnan":a,"hova":b,"cel":"ceges" if i==0 else "","megj":"=1+1"})
    assert n._utcel("Ügyfél","Otthon")=="ceges" and n._utcel("Otthon","Bolt") is None
    h=n.osszes()["ut_havi"]["2026-12"]; assert h["ceges"]=={"km":20.5,"db":1,"ar":0} and h["nincs"]["db"]==1
    t=(await (await c.get(f"/api/autonaplo/{e.entry_id}/utak.csv?ho=2026-12&cel=ceges")).read()).decode("utf-8-sig"); assert "2026-12-01;08:15;08:45;Otthon;Ügyfél;Céges;'=1+1;20,5" in t and "Összesen" in t and len(t.splitlines())==3
    await n.ment("ut",{"id":n.adat["utak"][1]["id"],"cel":"magan"}); assert n.adat["utak"][1]["cel"]=="magan" and n.adat["utak"][1]["hova"]=="Otthon"
    await n.ment("auto",{"terites":95}); assert n.osszes()["auto"]["terites"]==95
async def test_irat(hass,hass_client,freezer,tmp_path):
    hass.config.config_dir=str(tmp_path); h=async_mock_service(hass,"notify","mobil"); e=await fel(hass,ertesites="notify.mobil"); n=e.runtime_data; c=await hass_client()
    k=[(await (await c.post(f"/api/autonaplo/{e.entry_id}/kep/irat",data=jpg())).json())["kep"] for _ in range(2)]
    await n.ment("irat",{"nev":"KGFB","fajta":"biztositas","datum":(dt_util.now().date()+timedelta(5)).isoformat(),"kepek":",".join(k)+",../x"}); i=n.adat["irat"][0]; assert i["kepek"]==k
    await n.emlekeztet(); await n.emlekeztet(); assert [x.data["message"] for x in h]==["KGFB: még 5 nap"]
    await n.ment("irat",{"id":i["id"],"nev":"KGFB","datum":"2028-01-03","kepek":k[0]}); assert "szolt" not in n.adat["irat"][0]
    await hass.config_entries.async_reload(e.entry_id); m=mappa(hass,e.entry_id); assert (m/f"{k[0]}.jpg").exists() and not (m/f"{k[1]}.jpg").exists()
async def test_lista(hass,freezer):
    freezer.move_to("2026-10-15 09:30:00+02:00"); h=async_mock_service(hass,"notify","mobil"); e=await fel(hass,ertesites="notify.mobil"); n=e.runtime_data
    await n.ment("lista",{"evszak":"tel","tetel":"akku","kesz":True}); await n.ment("lista",{"evszak":"tel","nev":"Hólánc"}); await n.ment("gumi",{"nev":"T","evszak":"teli","be":6,"fent":True})
    l=n.osszes()["lista"]; assert l["most"]=="tel" and l["tel"]["ev"]=="2026" and sum(t["kesz"] for t in l["tel"]["tetelek"])==2 and l["tel"]["tetelek"][-1]["nev"]=="Hólánc"
    await n.emlekeztet(); await n.emlekeztet(); assert len(h)==1 and "teendők: 7" in h[0].data["message"]
    freezer.move_to("2027-10-15 09:30:00+02:00"); assert not next(t for t in n.osszes()["lista"]["tel"]["tetelek"] if t["id"]=="akku")["kesz"]
    assert L.szezon(date(2027,1,5))=={"tel":"2026-tel","nyar":"2027-nyar","most":"tel"} and L.szezon_szoljon(date(2026,12,29)) is None
