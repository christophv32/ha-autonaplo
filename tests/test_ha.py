import json
from datetime import timedelta
import pytest
from homeassistant.core import SupportsResponse
from homeassistant.util import dt as dt_util
from .kozos import MockConfigEntry, async_fire_time_changed, async_mock_service
from custom_components.autonaplo.const import DOMAIN
async def fel(hass,ny="hu",pn="HUF",**k):
    hass.config.language=ny; hass.config.currency=pn
    e=MockConfigEntry(domain=DOMAIN,title="Golf",data={"nev":"Golf","rendszam":"AAA-111","pontok_nap":365,"waze_regio":"eu",**k}); e.add_to_hass(hass)
    assert await hass.config_entries.async_setup(e.entry_id); await hass.async_block_till_done(); return e
async def test_flow(hass):
    hass.config.language="hu"; hass.config.currency="HUF"
    r=await hass.config_entries.flow.async_init(DOMAIN,context={"source":"user"}); assert r["type"]=="form"
    r=await hass.config_entries.flow.async_configure(r["flow_id"],{"nev":"Golf","pontok_nap":365,"waze_regio":"eu"}); assert r["type"]=="create_entry"; await hass.async_block_till_done()
    o=await hass.config_entries.options.async_init(r["result"].entry_id); o=await hass.config_entries.options.async_configure(o["flow_id"],{"nev":"Passat","pontok_nap":30,"waze_regio":"eu"}); assert o["type"]=="create_entry"; await hass.async_block_till_done()
    assert r["result"].runtime_data.auto["nev"]=="Passat"
async def test_ws_es_szenzor(hass,hass_ws_client):
    e=await fel(hass); c=await hass_ws_client(hass)
    async def t(**k):
        await c.send_json_auto_id({"type":"autonaplo/tesz","auto":e.entry_id,**k})
        while (m:=await c.receive_json())["type"]!="result": pass
        return m
    m=await t(mit="ment",fajta="tankolas",adat={"liter":"40","osszeg":"24000","km":"245000","datum":"2026-01-01"}); assert m["success"] and m["result"]["figyelmeztetes"] is None
    await t(mit="ment",fajta="tankolas",adat={"liter":40,"osszeg":24000,"km":245500,"datum":"2026-01-10"})
    m=await t(mit="ment",fajta="tankolas",adat={"liter":"x","osszeg":1}); assert not m["success"] and "liter" in m["error"]["message"]
    m=await t(mit="ment",fajta="tankolas",adat={"liter":1,"osszeg":600,"km":100,"datum":"2026-01-11"}); assert "Kisebb" in m["result"]["figyelmeztetes"]
    await hass.async_block_till_done()
    s={x.entity_id:x for x in hass.states.async_all()}; print({k:v.state for k,v in s.items()})
    f=next(v for k,v in s.items() if "fogyaszt" in k or "consumption" in k); assert f.state=="8.0"
    await t(mit="ment",fajta="emlekezteto",adat={"nev":"Olaj","km":250000,"ismet_km":15000,"ismet_ho":12})
    n=e.runtime_data; a=n.adat["emlekezteto"][0]["id"]
    assert (await t(mit="elvegez",azon=a,adat={"osszeg":35000,"km":249000,"datum":"2026-02-01"}))["success"]
    assert n.adat["emlekezteto"][0]["km"]==264000 and n.adat["koltseg"][0]["osszeg"]==35000 and n.osszes()["havi"]["2026-02"]["szerviz"]==35000
    json.dumps(n.osszes())
    assert await hass.config_entries.async_unload(e.entry_id)
async def test_ut(hass,freezer):
    e=await fel(hass,koveto="device_tracker.tel"); n=e.runtime_data
    hass.states.async_set("zone.home","0",{"latitude":47.5,"longitude":19.0,"radius":100,"friendly_name":"Otthon"})
    hivas=[]
    async def waze(call): hivas.append(call.data); return {"routes":[{"distance":14.2,"duration":20}]}
    hass.services.async_register("waze_travel_time","get_travel_times",waze,supports_response=SupportsResponse.ONLY)
    await n.ment("tankolas",{"liter":40,"osszeg":24000,"km":1000,"datum":"2026-01-01"}); await n.ment("tankolas",{"liter":40,"osszeg":24000,"km":1500,"datum":"2026-01-02"})
    await hass.services.async_call(DOMAIN,"ut_indul",{"lat":47.5,"lon":19.0},blocking=True)
    await hass.services.async_call(DOMAIN,"ut_indul",{"lat":47.9,"lon":19.0},blocking=True); assert len(n.ut.pontok)==1
    freezer.tick(600); hass.states.async_set("device_tracker.tel","not_home",{"latitude":47.6,"longitude":19.05,"gps_accuracy":20}); await hass.async_block_till_done()
    assert len(n.ut.pontok)==2
    # újraindítás közben is megmarad
    await hass.config_entries.async_reload(e.entry_id); n=e.runtime_data; assert len(n.ut.pontok)==2
    freezer.tick(600); await hass.services.async_call(DOMAIN,"ut_vege",{"lat":47.7,"lon":19.1},blocking=True)
    u=n.adat["utak"][0]; print(u); assert len(hivas)==2 and u["tav"]==28.4 and u["forras"]=="waze" and u["honnan"]=="Otthon" and u["perc"]==20 and u["ar"]==round(28.4*8/100*600)
    assert n.osszes()["becsult_km"]==1528
    # rövid mozgás nem út
    await n.ut_indul(47.7,19.1); await n.ut_vege(47.7,19.1); assert len(n.adat["utak"])==1
    # elfelejtett leállítás
    await n.ut_indul(47.7,19.1); freezer.tick(300); hass.states.async_set("device_tracker.tel","x",{"latitude":47.72,"longitude":19.1,"gps_accuracy":20}); await hass.async_block_till_done()
    freezer.tick(1500); async_fire_time_changed(hass); await hass.async_block_till_done(); assert n.ut is None and len(n.adat["utak"])==2
async def test_waze_hiba(hass,freezer):
    e=await fel(hass,koveto="device_tracker.tel"); n=e.runtime_data
    await n.ut_indul(47.5,19.0); freezer.tick(900); await n.ut_vege(47.6,19.0); assert n.adat["utak"][0]["becsult"] and n.adat["utak"][0]["forras"]=="gps"
async def test_ertesites(hass,freezer):
    h=async_mock_service(hass,"notify","mobil"); e=await fel(hass,ertesites="notify.mobil"); n=e.runtime_data
    d=(dt_util.now().date()+timedelta(days=5)).isoformat(); await n.ment("emlekezteto",{"nev":"Műszaki","datum":d})
    await n.emlekeztet(); await n.emlekeztet(); assert len(h)==1 and "még 5 nap" in h[0].data["message"]
async def test_torles(hass,hass_storage):
    e=await fel(hass); await e.runtime_data.ment("koltseg",{"kat":"egyeb","nev":"x","osszeg":1}); await e.runtime_data.torol("koltseg",e.runtime_data.adat["koltseg"][0]["id"]); assert not e.runtime_data.adat["koltseg"]
    await hass.config_entries.async_remove(e.entry_id); await hass.async_block_till_done(); assert f"{DOMAIN}.{e.entry_id}" not in hass_storage
async def test_motor(hass):
    """Motor: saját kép, két kerék, 2 mm-es határ, téli tárolás lista; villanymotornál nincs tank és olaj; vissza is váltható."""
    e=await fel(hass,jarmu="motor"); n=e.runtime_data; o=n.osszes(); assert o["auto"]["jarmu"]=="motor" and o["auto"]["tipus"]=="motor"
    await n.ment("auto",{"tipus":"chopper"}); assert n.osszes()["auto"]["tipus"]=="chopper"
    await n.ment("auto",{"tipus":"kombi"}); assert n.osszes()["auto"]["tipus"]=="motor"
    await n.ment("auto",{"hajtas":"hibrid"}); assert n.osszes()["hajtas"]=="uzemanyag"
    ids=lambda s:[t["id"] for t in n.osszes()["lista"][s]["tetelek"]]
    assert "m_tank" in ids("tel") and "m_olaj" in ids("nyar") and "teli" not in ids("tel")
    await n.ment("gumi",{"nev":"Road","evszak":"nyari","be":"2.4","bh":"2.1","fent":"1"}); g=n.osszes()["gumi"]["szettek"][0]
    assert g["min_profil"]==2.1 and g["hatar"]==2.0 and not g["csere"]
    assert next(t for t in n.osszes()["lista"]["nyar"]["tetelek"] if t["id"]=="m_gumi")["auto"]
    await n.ment("adatlap",{"lanc":"525, 16/45","villaolaj":"10W"}); assert n.osszes()["auto"]["adatlap"]=={"lanc":"525, 16/45","villaolaj":"10W"}
    await n.ment("auto",{"hajtas":"elektromos"}); assert "m_tank" not in ids("tel") and "m_olaj" not in ids("nyar")
    await n.ment("auto",{"jarmu":"auto"}); o=n.osszes(); assert o["auto"]["tipus"]=="hatch" and o["hajtas"]=="elektromos" and "m_moso" not in ids("tel")
async def test_motor_flow(hass):
    hass.config.language="hu"; hass.config.currency="HUF"
    r=await hass.config_entries.flow.async_init(DOMAIN,context={"source":"user"})
    r=await hass.config_entries.flow.async_configure(r["flow_id"],{"jarmu":"motor","nev":"Honda","pontok_nap":365,"waze_regio":"eu"}); await hass.async_block_till_done()
    assert r["result"].runtime_data.motor
    o=await hass.config_entries.options.async_init(r["result"].entry_id); await hass.config_entries.options.async_configure(o["flow_id"],{"nev":"CB","pontok_nap":30,"waze_regio":"eu"}); await hass.async_block_till_done()
    assert r["result"].runtime_data.motor
async def test_regi_naplo_auto(hass):
    """A korábbi naplókban nincs jármű mező: autó marad."""
    n=(await fel(hass)).runtime_data; assert n.osszes()["auto"]["jarmu"]=="auto" and n.osszes()["auto"]["tipus"]=="hatch"
async def test_ismeretlen_tipus(hass,hass_storage):
    """Kézzel átírt típus mellett is betölt, az alapképpel."""
    e=await fel(hass); n=e.runtime_data; n.adat["auto"]["tipus"]="sajat-kocsi"; await n._tar.async_save(n.adat); await hass.config_entries.async_reload(e.entry_id); await hass.async_block_till_done()
    assert e.runtime_data.osszes()["auto"]["tipus"]=="hatch"
def test_android_gombsav():
    """A kártya a HA saját alsó biztonsági sávját használja (az Android-app ezt állítja, nem az env-et)."""
    from pathlib import Path
    s=(Path(__file__).parents[1]/"custom_components/autonaplo/frontend/autonaplo-card.js").read_text()
    assert "--alul:var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px))" in s and s.count("env(safe-area-inset-bottom")==1
