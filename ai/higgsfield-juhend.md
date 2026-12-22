# Kaagvere peahoone: Higgsfieldi näidispildi juhend

Hoone on variant V1: kolmekorruseline torn ja seitse kahekorruselist boksi ühes hoones. Hoonemahtude alune pind on 576 m². Ehitisealune pind Kastre ÜP mõiste järgi, kuhu arvatakse ka rõdud ja torni galerii-terrassid, on umbes 635 m². Kehtivate eritingimuste p 5.3.3 lubab ühele hoonele kuni 400 m², seega eeldab see pilt eritingimuste muutmist.

## Failid

| Fail | Mis see on |
|---|---|
| kaagvere-clay-N.png, -S, -T, -A | hele alusvaade: N jõe poolt silmade kõrguselt, S esiväljakult, T torn ja välistrepp kagust lähedalt, A linnulennult kirdest |
| kaagvere-varv-N.png, -S, -T, -A | samad vaated tumedana |
| viide-1-tumedad-puitpaneelid.png | tumedad fassaadid, akende ümber soojad paneelid |
| viide-2-valistrepid.png | fassaadist eenduvad sirged välistrepid |
| viide-3-tellis.png | punakaspruunid kahekorruselised majad |
| kaust ei-kasuta | kaks fotot, mida Higgsfieldi ei lisata (põhjus allpool) |

Alusvaated on 1600 × 900 pikslit (16:9). Viitefotod on Maa- ja Ruumiameti kaldaerofotod Tartu uusarendustest.

## Sammud

1. Ava higgsfield.ai → Image → **Nano Banana Pro** (tasuta paketis olemas).
2. Vali **Multi-reference** ja lisa pildid selles järjekorras:

| Värvilahendus | Pilt 1 | Pilt 2 | Pilt 3 |
|---|---|---|---|
| Grafiit ja puit (põhiprompt) | varv- või clay-alus | viide-1 | viide-2 |
| Tellis | clay-alus | viide-3 | viide-2 |
| Must puit ja lehis | varv-alus | viide-2 | – |
| Hall krohv ja vana punane tellis | clay-alus | viide-2 | – |

3. Kleebi põhiprompt. Teise värvilahenduse puhul asenda read, mida selle lahenduse juures nimetatakse. Lisa lõppu ühe vaate rida.
4. Kuvasuhe 16:9, resolutsioon 2K.
5. Kontrolli iga tulemust:
   - torn on 3 korrust ja kelpkatusega, boksid 2 korrust ja viilkatusega;
   - välistrepp on ainult tornil ja ainult lõuna pool;
   - rõdud on ainult boksidel ja jõe pool; torni jõepoolsel küljel on ainult aknad;
   - jõe pool ei ole eraaedu, hekke ega piirdeaedu ja vaade jõele on vaba;
   - lamekatust, päikesepaneele, erksaid värve ega plast- või komposiitplaate ei ole;
   - boksid: N- ja A-vaates loe rõdusid (5 ühel pool torni, 2 teisel), S-vaates välisuksi (2 + 5, üks võib jääda trepi taha); T-vaates bokse ei loe.

   Kui midagi on valesti, genereeri uuesti. Vajadusel lisa prompti algusesse „Keep the exact massing of image 1.“ (mitte kinnise trepikojaga variandis).
6. Et vaated oleksid ühesugused, tee esmalt üks vaade (näiteks S). Kui see on hea, lõika sellelt vesimärk ära, lisa see teiste vaadete juurde viimaseks pildiks ja prompti lõppu rida: `The last attached image is a render of the same building: match its materials, colours and details exactly, but ignore any watermark or text in it; take the geometry only from image 1.`

Tasuta paketis võib pildile tulla Higgsfieldi vesimärk ja korraga saab teha ühe genereerimise.

## Põhiprompt: grafiit ja puit (inglise keeles)

```
Photorealistic architectural photograph. Turn the attached 3D massing model (image 1) into a real, finished building, keeping its exact geometry, camera angle and proportions: one long building made of a three-storey tower with a low hipped roof and seven attached two-storey terraced homes with pitched roofs whose ridges run along the length of the building. Do not add or remove floors, homes, dormers, roof windows, porches, canopies or external stairs.
Location: an old Estonian manor park on the bank of the Emajõgi river, mown lawn on historic grass terraces stepping down towards the river with an open view to the river, mature oak, lime and elm trees, late summer afternoon, soft warm sunlight, light clouds.
Materials (premium, calm, Nordic, all natural): walls in smooth dark graphite mineral render; warm natural larch wood panels framing the window groups; roof in matt dark grey standing-seam metal, clearly a different material from the walls, with a thin eave; dark grey wood-aluminium window frames; reclaimed old red brick only as flush surrounds around the front doors; light grey steel stair with larch treads, and larch slat railings on the tower galleries.
River side: on each of the seven terraced homes only, large floor-to-ceiling glazing on the ground floor opening onto a shallow wooden terrace (about 3 m deep) close to the facade, and one upper-floor balcony with a frameless glass balustrade. Beyond the terraces lies one shared open park lawn: no private gardens, no hedges, no fences. The tower's river facade has windows only, no balconies or terraces.
Front side: the entrances sit in one continuous facade with a single 1 m step, exactly as in image 1, so the whole reads as one building; every terraced home has a front door set flush in the wall with a reclaimed red brick surround, no porch, no canopy, no projection. Only the tower has an external stair: one open steel staircase on its front (south) side leading to wooden-slatted galleries on the tower's two upper floors, as a design feature.
Image 2 is an aerial photo of recent Tartu housing: take from it only the dark facades with warm panels framing the windows. Image 3 is an aerial photo of recent Tartu housing: take from it only the light steel frame, slim stringers and railing detailing of the external stair, not its layout; keep the switchback layout, position and size of the stair in image 1, and use it only for the tower's single stair. From images 2 and 3 do not take flat roofs, building height, the white multi-storey apartment blocks, solar panels, parking lots or cars; keep the pitched and hipped roofs and the exact massing of image 1.
No people in the foreground, no cars, no fences, no text, no logos, no bright accent colours, no plastic or composite cladding, no fibre-cement boards, no tile-pattern metal roofing.
```

## Vaate read (lisa põhiprompti lõppu)

- **N, jõe poolt:** `View from the river side (north) at eye level from the lawn; show the large glazing, terraces and glass balconies of the terraced homes.`
- **S, esiväljakult:** `View from the front courtyard (south) along a gravel path; show the entrances with red brick surrounds and the tower's external stair.`
- **T, torn:** `Close view of the tower and its external stair from the south-east; focus on the steel stair, larch treads and slatted galleries.`
- **A, linnulennult:** `Drone view from the north-east, about 35 m high, showing the whole building within the manor park.`

## Teised värvilahendused

### Tellis (viide-3)

Pildid: clay-alus, viide-3, viide-2. Asenda põhipromptis kolm rida: „Materials“, „Front side“ ja „Image 2 …“. S-vaates kasuta allolevat S-rida.

```
Materials (premium, calm, Nordic, all natural): walls in reclaimed red-brown brick with thin light lime-render bands at floor level; roof in matt graphite standing-seam metal, clearly a different material from the walls, with a thin eave; graphite wood-aluminium window frames; light grey steel stair with larch treads, and larch slat railings on the tower galleries.
Front side: the entrances sit in one continuous brick facade with a single 1 m step, exactly as in image 1, so the whole reads as one building; every terraced home has a front door in a recessed opening with a larch timber frame, no porch, no canopy, no projection. Only the tower has an external stair: one open steel staircase on its front (south) side leading to wooden-slatted galleries on the tower's two upper floors, as a design feature.
Image 2 is an aerial photo of recent Tartu housing: take from it only the warm red-brown wall colour and the rhythm of light horizontal bands. Image 3 is an aerial photo of recent Tartu housing: take from it only the light steel frame, slim stringers and railing detailing of the external stair, not its layout; keep the switchback layout, position and size of the stair in image 1, and use it only for the tower's single stair. From images 2 and 3 do not take flat roofs, building height, light grey or white walls, the white multi-storey apartment blocks, solar panels, parking lots, cars, the construction site, bare soil, the early-spring season or bare trees; keep the late-summer setting, the pitched and hipped roofs and the exact massing of image 1.
```

S-rida: `View from the front courtyard (south) along a gravel path; show the entrances and the tower's external stair.`

Fotol ei erista, kas fassaad on tellis või punakaspruun puitlaudis [KONTROLLIMATA]. Fotolt võetakse ainult toon, materjali määrab prompt.

### Must puit ja lehis

Pildid: varv-alus, viide-2. Asenda „Materials“ rida ja „Image 2 …“ rida:

```
Materials (premium, calm, Nordic, all natural): walls in vertical black-brown stained spruce boards; untreated larch around the window groups; black standing-seam metal roof; black wood-aluminium windows; reclaimed red brick only as flush surrounds around the front doors; light grey steel stair with larch treads, and larch slat railings on the tower galleries.
Image 2 is an aerial photo of recent Tartu housing: take from it only the light steel frame, slim stringers and railing detailing of the external stair, not its layout; keep the switchback layout, position and size of the stair in image 1, and use it only for the tower's single stair. Do not take its wall colours, flat roofs, building height, the white multi-storey apartment blocks, solar panels, parking lots or cars; keep the pitched and hipped roofs and the exact massing of image 1.
```

### Hall krohv ja vana punane tellis

Pildid: clay-alus, viide-2. Asenda „Materials“ rida ja „Image 2 …“ rida (sama „Image 2 …“ rida mis eelmises lahenduses):

```
Materials (premium, calm, Nordic, all natural): walls in warm light grey mineral render; the tower's ground floor and the front-door surrounds in reclaimed old red brick; graphite standing-seam metal roof; graphite wood-aluminium windows; light grey steel stair with larch treads, and larch slat railings on the tower galleries.
```

## Miks kaks fotot on kaustas ei-kasuta

- **kaldfoto-erksad-pinnad.png:** majadel on erkrohelised, erkpunased ja erksinised pinnad. Kehtivate eritingimuste p 5.3.6: „Keelatud on erksad värvilahendused.“ Viitena võib Higgsfield need värvid üle võtta.
- **kaldfoto-varjus-fassaadid.png:** fassaadid on sügavas varjus ja katused on täis päikesepaneele, nii et materjali sealt ei loe.
- Ka viide-1, viide-2 ja viide-3 majadel on lamekatused. Kehtivate eritingimuste p 5.3.3 nõuab viil- või kelpkatust. Promptis hoiab katuseid lause „do not take flat roofs … keep the pitched and hipped roofs“, kuid kontrolli igat tulemust.

## Ideed fotodelt projektile, mitte pildile

- **Nihutatud boksid idaosas.** viide-3 majade katuse- ja varjukontuur on tagaküljel astmeline. Kas boksid on päriselt nihutatud, fotolt kindlalt ei loe [KONTROLLIMATA]; vaata kohapeal või teiselt fotolt. Nihutamine sobib idaosa ridaelamutele. Muinsuskaitseameti 11.12.2026 kirja p 3 seab eritingimuste muutmise põhimõtteks, et kaitsevööndi hoonestus „peab olema keskkonda arvestavalt liigendatud (paigutatud üksteise suhtes nurga alla ja/või nihutatuna) ning vältida tuleb pika ühtlase hoonerea kujunemist“. Kehtivates eritingimustes seda nõuet veel ei ole.
- **Peahoonel ainult väike nihe.** Sama kirja p 2 järgi peab peahoone asukohta kavandatav hoonestus olema „tajutav ühe arhitektuurse tervikuna“. V1-s on idapoolsed boksid nihutatud kahes astmes 1 m võrra; see on väike ja hoone jääb tervikuks. Suuremaid nihkeid peahoonel väldi. Seepärast on ka promptis sissepääsud ühes pidevas fassaadis ning ilma varikatuste ja eenditeta.
- **Abihoone parkla juures.** Enamikus Tartu näidetes (viide-1, viide-2 ja mõlemad fotod kaustas ei-kasuta) on parkla juures väike eraldi abihoone. Kaagveres tuleb panipaigad, prügi ja rattad samuti lahendada. Kastre ÜP p 2.5.2 p 2 lubab korter- ja ridaelamu krundile „vaid 1 ühiskasutatav abihoone“. ÜP p 2.1.2 lubab aga korter- ja ridaelamu krundile kaks kuni 20 m² ühiskasutatavat hoonet (näiteks rattavarjualune, prügimaja), mis võivad olla hoonestusalast väljas, ning lisaks kaks kuni 12 m² ja alla 3 m kõrgust hoonet. Need kohad on omavahel pinges ja vajavad valla seisukohta. Mõisapargis vajab iga lisahoone ka Muinsuskaitseameti nõusolekut; eritingimused ja MKA kiri lubavad peahoone asukohale kuni kaks hoonet.
- **Eraaiad jõe poole ei sobi.** Tartu näidetes on boksidel hekkidega eraaiad. Kaagveres jääb jõe poole tagaväljak, mille kohta kehtivate eritingimuste p 5.5.8 ütleb: „Tagaväljakul tuleb säilitada ja taastada astmeliselt langev reljeef (terrassid) ning taastada ja säilitada avatud vaade Emajõele … Kogu tagaväljak tuleb säilitada“. Peahoone ala ja park peavad jääma üheks krundiks (p 5.2.2) ning ÜP järgi ei ole mõisapargis kruntide piiramine piirdeaiaga üldjuhul lubatud. Seepärast on boksidel ainult kuni 3 m sügavused terrassid fassaadi ees.

## Kinnise trepikojaga variant

Hoone liik on lahtine ja seda ei otsusta trepp. Kastre ÜP mõisted:

- korterelamu on „Kolme ja enama korteriga elamu, kus iga korter ei oma eraldi sissepääsu“;
- ridaelamu „Moodustub kolme või enama külgneva/plokistatud, omaette sissepääsuga elamust“.

V1 seitse boksi oma välisustega annavad hoonele ridaelamu tunnused, millele kehtib 2 korrust ja 9 m, ükskõik milline on torni trepp. Kinnine ühine trepikoda toetab ainult torni lugemist korterelamuks. Hoone liigi peab vald kirjalikult ütlema.

Kui tahad pilti kinnise trepikojaga, tee põhipromptis need muudatused:

1. Esimese rea viimane lause „Do not add or remove …“ asenda lausega: `Do not add or remove floors, homes, dormers, roof windows, porches or canopies. The only change to image 1: the open stair on the tower's south side becomes one enclosed glazed stair tower on the same footprint.`
2. „Front side“ real asenda lause „Only the tower has an external stair: …“ lausega: `The tower has one glazed shared stair tower wrapped in vertical larch slats on its front (south) side; the two upper-floor galleries remain, reached from the stair tower, with larch slat railings; there are no open external stairs.`
3. „Materials“ realt kustuta „; light grey steel stair with larch treads, and larch slat railings on the tower galleries“ (koos semikooloniga).
4. Ära lisa viide-2. Kustuta „Image 3 …“ lause, kirjuta „From images 2 and 3“ asemele „From image 2“ ja sama lause lõpus „the exact massing of image 1“ asemele „the massing of image 1 apart from the stair tower“.
5. S-vaate rida: `View from the front courtyard (south) along a gravel path; show the entrances with red brick surrounds and the tower's glazed stair tower.`
6. T-vaate rida: `Close view of the tower and its glazed, timber-slatted stair tower from the south-east.`

Pilt 1 näitab lahtist treppi, nii et selles kohas hoone kuju muutub. Ära kasuta selles variandis lisarida „Keep the exact massing of image 1.“ Kontrolli, et ülejäänud maht jääb samaks.

## Kasutamine

Need on illustratiivsed pildid, mitte projekt. Aknad ja detailid on tehisintellekti oletus. Enne kui näitad pilti vallale või Muinsuskaitseametile, võrdle seda alusvaatega ja märgi pildile „illustratiivne“ ning „eeldab eritingimuste p 5.3.3 muutmist (400 m² ühe hoone kohta)“.
