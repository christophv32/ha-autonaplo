from datetime import date
from custom_components.autonaplo import logika as L
T=lambda d,km,l=40,o=24000,tele=True:{"id":d,"datum":d,"km":km,"liter":l,"osszeg":o,"tele":tele}
def test_elso_nem_minusz():
    r=L.fogyasztas([T("2026-01-01",245000)]); s=r["sorok"][0]
    assert r["atlag"] is None and s["tav"] is None and s["kiindulo"]
def test_fogyasztas():
    assert L.fogyasztas([T("2026-01-01",245000),T("2026-01-10",245500)])["atlag"]==8
    assert L.fogyasztas([T("2026-01-01",245000),T("2026-01-05",245200,10,6000,False),T("2026-01-10",245500,30)])["atlag"]==8
    assert L.fogyasztas([T("2026-01-10",245500),T("2026-01-01",245000)])["atlag"]==8
    r=L.fogyasztas([T("2026-01-01",245000),T("2026-01-05",24550),T("2026-01-10",245500)])
    assert r["sorok"][1]["km_hiba"] and all((s["tav"] or 0)>=0 and (s["fogyasztas"] or 0)>=0 for s in r["sorok"])
    assert L.fogyasztas([T("2026-01-01",245000),T("2026-01-05",None,10),T("2026-01-10",245500,30)])["atlag"]==8
def test_km():
    t=[T("2026-01-01",100),T("2026-02-01",900)]
    assert L.km_figyelmeztetes(50,t,"2026-03-01") and L.km_figyelmeztetes(950,t,"2026-01-15") and not L.km_figyelmeztetes(500,t,"2026-01-15") and not L.km_figyelmeztetes(5,[],"2026-01-01")
def test_honap(): assert L.honap_plusz(date(2027,1,31),1)==date(2027,2,28) and L.honap_plusz(date(2026,12,15),24)==date(2028,12,15)
def test_emlek():
    a=L.emlekezteto_allapot({"nev":"x","datum":"2027-01-15","km":None},date(2026,12,28),100); assert a["nap"]==18 and a["allapot"]=="hamarosan" and L.ertesitendo(a)=="elore"
    a["szolt"]="elore"; assert L.ertesitendo(a) is None
    a=L.emlekezteto_allapot({"nev":"x","datum":None,"km":150000},date(2026,12,28),150010); assert a["allapot"]=="lejart" and L.ertesitendo(a)=="lejart"
    k=L.kovetkezo({"nev":"olaj","ismet_ho":12,"ismet_km":15000,"szolt":"1"},date(2026,12,28),150000); assert k["km"]==165000 and k["datum"]=="2027-12-28" and "szolt" not in k
def test_ut():
    u=L.Utepito(0); assert u.pont(0,47.5,19.0,10) and not u.pont(5,47.50001,19.0,10) and not u.pont(6,47.6,19.0,10) and not u.pont(60,47.505,19.0,500) and u.pont(60,47.505,19.0,10)
    assert .54<u.tav_km<.57 and u.hezagos
