# Autónapló

![Az Autónapló kártya](images/kartya.jpg)

Tankolás, költségek, szerviz-emlékeztetők és útnapló Home Assistantban, saját kártyával. Minden adat a saját gépeden marad.

> **Korai változat.** Most először kerül ki, ezért jöhetnek elő hibák. Mielőtt a régi naplódat átköltözteted, tartsd meg az eredetit is.

## Mit tud?

- **Tankolás:** liter, összeg, km és kút. A fogyasztást tele tanktól tele tankig számolja, a résztankolást és a kihagyott km-t is kezeli. Az első tankolás a kiindulópont.
- **Blokkfotó:** a blokkról a kút, a dátum, a liter és az összeg, a műszerfalról a km kerül az űrlapba. A saját gépeden fut, felhő és AI-előfizetés nélkül. Mentés előtt mindig te nézed át.
- **Költségek:** üzemanyag, szerviz, biztosítás, parkolás, matrica és egyéb, választható időszakkal és havi részletezéssel.
- **Emlékeztetők:** dátum vagy km szerint, amelyik előbb jön. Szól előre, egy héttel előtte, egy nappal előtte és lejáratkor. Ha kész, beállítja a következőt.
- **Útnapló:** útvonal térképen, táv, idő és becsült üzemanyagköltség. Külön app nem kell hozzá.
- **Több tételes szerviz:** egy szervizben több tétel, külön árral. Bejelölöd, mi készült el, és mindegyik emlékeztető a következő időpontra ugrik.
- **Az autó adatai:** olaj, izzók, guminyomás, akkumulátor és ablaktörlő egy helyen, hogy a boltban kéznél legyen.
- **Éves összegzés:** az év költsége, kilométere és fogyasztása az előző évhez mérve. A vételárral együtt azt is látod, mennyibe került eddig az autó.
- **Kimutatások:** fogyasztás, literár, kutak, egy kilométer ára, napi, havi és éves átlagok, megtett út.
- **Gumik:** szettek, profilmélység, futott km, csere és tárolási hely.
- **Szerviztörténet PDF-ben**, például eladáshoz, a km-állások grafikonjával.
- **Navigálás:** Waze vagy Google Maps indítása címre, zónára vagy benzinkútra.
- **Parkolás:** az út végén elmenti, hol áll az autó, szól a lejárat előtt, és felveszi a fizetős parkolást.
- **Import és export:** Fuelio-, Olajfolt-, Drivvo- és Spritmonitor-fájl vagy saját CSV átvétele előnézettel, ismétlések nélkül, visszavonhatóan. Mentés Fuelio formátumban.
- **Kesztyűtartó:** biztosítás, forgalmi, garancia fotóval és lejárattal.
- **Motor:** benzines és elektromos motor vagy robogó, saját képpel, első és hátsó gumival, láncos adatlappal és emlékeztetőkkel, télen tárolási, tavasszal szezonkezdő listával.
- **Elektromos és plug-in hibrid:** kWh-s fogyasztás, otthoni áramár, töltések számlából, levélből vagy a fali töltő mérőjéből.
- **Értesítések:** havi összefoglaló, fogy az üzemanyag, tartósan megugrott a fogyasztás.
- **Nyelvek:** magyar, angol, német, szlovák, román és szerb, a Home Assistant nyelve és pénzneme szerint. Az Autó oldal jobb felső sarkában másikat is választhatsz, ez az értesítésekre és a PDF-re is érvényes.
- **Szezonális lista** tél és nyár előtt, saját tételekkel.
- **Útnyilvántartás:** céges és magánutak, havi összesítés, letöltés Excelhez.
- **Az autód képe:** választható karosszéria és szín, vagy a saját fotód. Átlátszó hátterű PNG-vel a legszebb.
- **Több jármű:** mindegyiket külön veszed fel, és a kártyán a nevére koppintva váltasz. Ha egy kártyán mindig ugyanazt akarod látni, add meg a nevét a kártya beállításában.
- **Telefonon teljes képernyő:** ha a kártya egyedül van egy *Panel (single card)* nézetben, telefonon magától kitölti a képernyőt.

## Telepítés

1. HACS → ⋮ → **Custom repositories** → `https://github.com/christophv32/ha-autonaplo`, típus: **Integration**
2. Telepítsd az **Autónaplót**, majd indítsd újra a Home Assistantet.
3. **Settings → Devices & services → Add integration → Autónapló**. Autónként egyszer add hozzá.
4. Vedd fel a kártyát a dashboardra:

```yaml
type: custom:autonaplo-card
auto: Golf   # csak akkor kell, ha több autód van
```

A kártya magától bekerül a dashboard erőforrásai közé. Ha YAML-ban kezeled őket, és a kártya helyén „Configuration error” áll, add hozzá a `/autonaplo_fajlok/autonaplo-card.js` címet, típus: `module`. Telepítés után a telefonos appot zárd be és nyisd meg újra.

## Átlagár

Ha a beállításokban kiválasztasz egy üzemanyagár-szenzort, az aznapi tankolásnál látod, mennyivel fizettél az átlagár alatt vagy fölött, az éves összegzésben pedig az összeset. Olyan szenzort válassz, amelyik a te üzemanyagod árát mutatja. A régebbi tankolásokhoz nem számol ilyet.

## Útnapló

1. Az integráció beállításaiban válaszd ki a telefonod helymeghatározóját (a Home Assistant appból).
2. Hívd meg az `autonaplo.ut_indul` műveletet, amikor beszállsz, és az `autonaplo.ut_vege` műveletet, amikor kiszállsz. Ezt indíthatja például a CarPlay vagy az autó Bluetooth-kapcsolata.
3. Ha a művelet megkapja a `lat` és `lon` értéket, az indulás és az érkezés helye pontos lesz.

A telefon ritkán küld helyzetet, hogy kímélje az akkumulátort. Ha telepítve van a **Waze Travel Time** integráció, a hiányzó szakaszok távját a Waze útvonala adja. Ilyenkor az indulás, az érkezés és a köztes pontok koordinátája a Waze-hez kerül. A térkép csempéi az OpenStreetMap szerveréről töltődnek be.

Ha elfelejted lezárni, az út 20 perc mozdulatlanság után magától véget ér. A 300 méternél rövidebb út nem kerül be. A táv becslés, a pontos értéket a beírt km-állás adja.

## Blokkfotó

1. **Settings → Apps** (korábban Add-ons) → **App store** → ⋮ → **Repositories**: add hozzá ugyanezt a címet, `https://github.com/christophv32/ha-autonaplo`. Utána telepítsd és indítsd el az **Autónapló blokkolvasó** kiegészítőt. A telepítés percekig tarthat. 64 bites gép és kb. 600 MB szabad memória kell hozzá, és Home Assistant OS vagy Supervised rendszer.
2. Ha ugyanazon a gépen fut, nincs más teendő. Frissítéskor a kiegészítőt is frissítsd, ne csak az integrációt. Ha máshol, add meg a címét az integráció beállításaiban.

A fotó a saját gépedet nem hagyja el, ezért a saját blokkjaidon nem kell semmit kitakarnod.

| Kút | Valódi blokkon kipróbálva |
| --- | --- |
| MOL | igen, Move-kedvezménnyel és védett árral is |
| OMV | igen, hatósági árral is |
| Orlen | igen, kedvezménnyel is |
| Auchan (MH Benzinkutak) | igen |
| M-Petrol | igen, automatával is |
| Shell | igen |
| MÁV-kutak és kisebb, független kutak | igen, több különböző |
| JET, Ausztria | igen, euróban |
| Más | ha a liter, a literár és az összeg rajta van, jó eséllyel |

**Kilométeróra:** digitális kijelzőn, nappal és sötétben is kipróbálva, 11 különböző műszerfalon. Fotózz közelről, élesen: a kormány mögül, távolról készült képen a szám gyakran olvashatatlan. Ha nem biztos a számban, üresen hagyja, és kézzel írod be. Mutatós vagy görgős számlálót még nem láttam.

Az üzemanyagra adott kedvezményt levonja, a bolti tételeket kihagyja. Ha valamiben nem biztos, szól. A kézírást nem olvassa.

A fotók a `config/autonaplo_kepek` mappába kerülnek, a mentésnek is részei, és csak bejelentkezve nyithatók meg.

## Régi napló átvétele

Az Autó oldalon koppints az **Import, export** csempére, és válaszd ki a fájlt. Mentés előtt látod, hány tankolást és költséget talált. Az Olajfolt mentésében több jármű is lehet, ott kiválasztod, melyik kerüljön ehhez az autóhoz; az izzók és a többi autóadat is átjön. Saját táblázatnál az első sor legyen a fejléc, például: `Dátum;Kilométeróra;Liter;Fizetve;Kút`. A pénznemet nem váltja át. Ár nélkül is megy, például egy régi füzetből: `Dátum;Kilométeróra;Liter`. Ilyenkor a fogyasztás kiszámolódik, a költség nem. A tankolás és a szerviz egy táblázatban is lehet: `Dátum;Típus;Megnevezés;Kilométeróra;Liter;Összeg`, a szerviznél a liter üres marad.

Az iratok fotói titkosítás nélkül a Home Assistant beállítási mappájában vannak, és minden bejelentkezett felhasználó megnyithatja őket. Az útnyilvántartás segédlet: adózáshoz egyeztesd a könyvelőddel, mit kér.

## Fizetős parkolás

- **Kézzel:** összeg beírása vagy parkolójegy fotózása, percre megadott lejárattal.
- **Fizetős helyek:** egyszer megadod az óradíjat és az időszakot. Ha ott állsz meg, szól, elinduláskor pedig beírja a becsült díjat. Az ünnepnapokat nem ismeri.
- **E-mailből:** ha a parkolóappod levelet küld a díjról (a Simple „Parkolás bizonylat” levelével kipróbálva), az IMAP integráció új leveléből felismeri az összeget, és a becslést erre cseréli. A zónát, a rendszámot és a dátumot is kiveszi, ha benne van; más rendszámú autó parkolását kihagyja. Az IMAP beállításainál szűkíts a parkolóapp feladójára, és emeld meg a **Max message size** értékét, mert a hosszú levél vége különben lemarad. Több autónál a levélben szerepelnie kell a rendszámnak.

## Motor

Új jármű felvételekor választhatod, hogy autó vagy motor. Ha már felvetted, a jármű oldalának alján, a **Jármű, értesítések** pontban átállíthatod, az adatok megmaradnak.

## Elektromos autó

A hajtást az Autó oldal alján, a **Jármű, értesítések** pontban állítod be. A fogyasztást azonos töltöttségtől számolja, ezért jelöld, ha a szokásos szintig töltöttél.

- **Otthon:** add meg az áramárat. Ha a beállításoknál kiválasztod a fali töltő vagy okoskonnektor összesített kWh-mérőjét, a töltés a vége után 45 perccel magától bekerül.
- **Nyilvános töltőn:** töltsd fel a számlát PDF-ben vagy fotón.
- **E-mailből:** az IMAP integráció új leveléből felismeri a kWh-t és az összeget, a csatolt PDF-számlából is. Az IMAP beállításainál szűkíts a töltőszolgáltató feladójára.

| Szolgáltató | Hogyan jut el a számla |
| --- | --- |
| E.ON Drive / EDRI | PDF-számlából vagy az app Töltési előzmény oldalának képernyőképéről, mindkettő valódin kipróbálva |
| MOL Plugee | e-mailben |
| IONITY | az appból indított töltésnél e-mailben, egyébként a receipts.ionity.eu oldalról |
| Mobiliti | az app Értesítések oldalának képernyőképéről, egyszerre több töltés is, valódi képen kipróbálva; Androidon értesítésből automatikusan |
| Parkl | az app nyugtájának képernyőképéről, valódi képen kipróbálva |
| Tesla | nem küld levelet; az appból letöltött számla képéről, valódi számlán kipróbálva |

**Android értesítésből:** a Home Assistant appban kapcsold be a **Last notification** szenzort, engedélyezd benne csak a töltő- és parkolóappokat, majd válaszd ki az Autónapló beállításaiban. A szenzor az engedélyezett appok minden értesítését átadja a Home Assistantnak, ezért ne engedj be mást. iPhone-on ilyen nincs.

Ha az autód integrációja ad km-óra szenzort, azt is kiválaszthatod, és nem kell beírnod az óraállást.

## Más országban

Az összegeket a Home Assistantban beállított pénznemben kezeli. A forintos és az eurós blokkot olvassa; ha a blokk más pénznemű, mint a Home Assistant, te írod be az árfolyamot, és átváltja. Más pénznemnél a fotó csatolódik, az adatot kézzel írod be. A fordítások gépi segítséggel készültek, a javításokat szívesen fogadom.

## Külső szolgáltatások

A térkép csempéi az OpenStreetMap kiszolgálójáról töltődnek le. Ha a Waze Travel Time integráció is fut, a hiányos utak kezdő- és végpontja a Waze-hez kerül. A Waze és a Google Maps gomb a választott célt adja át. Más adat nem hagyja el a gépedet.

## Entitások

Kilométeróra, átlagfogyasztás, energia kilométerenként, idei költség, következő teendő, következő határidő, úton van-e. Emlékeztetőkor `autonaplo_emlekezteto` esemény is érkezik, erre saját automatizálást építhetsz.

## Hiba, ötlet

Nyiss egy [hibajegyet](https://github.com/christophv32/ha-autonaplo/issues). **Az oda feltöltött képet mindenki látja**, ezért blokkot, számlát vagy képernyőképet csak úgy csatolj, hogy a nevet, a címet, a rendszámot, a kártyaszámot és az azonosítókat kitakartad.

## Köszönet

Az autók képei mesterséges intelligenciával (OpenAI) készültek, nem valódi típusokat ábrázolnak. 
A kerék képe a vinish.dev „Hot Hatchback” 3D-modelljéből készült (CC BY 4.0), módosítva. A PDF betűtípusa Liberation Sans (SIL OFL 1.1).
