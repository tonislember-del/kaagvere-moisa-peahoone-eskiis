# Kaagvere: renderdusjuhend (ridaelamud B ja E, peahoone V1 ja V3)

Kaustas on kõik, mida renderdamiseks vaja: alusvaated (savi ja värvis), 3D-mudelifailid ning promptid. Hinnad on tootjate lehtedelt seisuga 16.12.2026, USA dollarites ja käibemaksuta; Eestis võivad need erineda.

## Enne alustamist: probleemid

1. **Pildi-AI ei hoia geomeetriat kindlalt.** Higgsfieldi enda juhend ütleb: „Preservation remains a review criterion, not a guarantee.“ Mudel võib muuta katuse kallet, boksi arvu, akende kohti ja kõrgust. Muinsuskaitseametile ja vallale näidatav pilt peab tulema täpsest 3D-mudelist (tee 2 või 3 allpool) või olema iga detaili osas alusvaatega võrreldud.
2. **Higgsfieldi tasuta paketis on vesimärk ja krediite ei ole.** Tasuta paketis on piiratud mudelid (nt Nano Banana Pro), üks genereerimine korraga ja pildil võib olla nähtav vesimärk. Tellimus ei puhasta vanu pilte: need tuleb uuesti genereerida. Seega tee tasuta paketis ainult proovid.
3. **Higgsfield võib Teie pilte kasutada mudelite treenimiseks** (kasutustingimuste järgi, välja arvatud Enterprise-lepingu korral). Kooskõlastamata kavand läheb nii kolmanda osapoole kätte. ArchiVinci tingimused lubavad sisendeid isegi avalikult näidata; seda teenust ära kasuta.
4. **B ja E kõrvuti on kaks erinevat arhitektuurikeelt**: B on viil igal boksil musta raamiga, E üks pikk hari lehisest. Katuse kalle on mõlemal sama (29°), nagu üldplaneering soovitab. Kui tahate, et idaosa loeks ühe ansamblina, võib E-le anda B musta raami ja lehise süvendid ka ühe harja all.
5. **V1 ja V3 eeldavad mõlemad eritingimuste muutmist** (ühe hoone alune pind üle 400 m²). Märgi see igale pildile, mida ametitele näitad.

## Kus renderdada

| Tee | Mis | Geomeetria | Hind | Millal |
|---|---|---|---|---|
| 1. Higgsfield | pildi-AI alusvaatest (PNG) | ei ole tagatud, kontrolli igat pilti | tasuta proovid vesimärgiga; Plus $59/kuu (1 200 krediiti), aastamaksega $30/kuu | kiired meeleolu- ja müügipildid |
| 2. Rendair AI | brauseris, loeb 3D-mudeli (GLB) otse | tootja järgi jääb mudelist | tasuta 20 krediiti ainult isiklikuks kasutuseks; äriline kasutus alates Starter $19/kuu; HD-väljund alles Pro $49/kuu | täpsem pilt ilma programmi õppimata |
| 3. Päris renderdus 3D-mudelist | Twinmotion (Windows ja Mac) või Blender, vajadusel visualiseerija | täpne | Twinmotion tasuta, ka äriliseks, kui kasutaja ettevõtte viimase 12 kuu tulu koos kaasatud rahaga on alla 1 mln $, muidu $445 aastas; Blender alati tasuta | ametitele esitatavad pildid ja müügi põhipildid |

**Soovitus:** tee Higgsfieldis tasuta paketis proovid (B, E, V1, V3, igaühel üks vaade). Kui materjalid ja meeleolu sobivad, tellige põhipildid teel 3: Twinmotioni või Blenderiga visualiseerija saab kausta GLB-failid ja sama prompti tekstina kirjelduseks. Kui tahate ise ja kiiresti, siis tee 2 (Rendair) GLB-failiga.

Teised kontrollitud võimalused: mnml.ai ($29/kuu, äriline litsents, 8K suurendus, „keeps the geometry you drew“); Chaos Veras (veebis; vana „Geometry Override“ liugur on ainult vanematel SD-mudelitel, uutel mitte); D5 Render (päris renderdus, tasuta Community versioon on ainult mitteäriliseks kasutuseks, äriliseks Pro $38/kuu, ainult Windows ja videokaardiga).

## Failid

| Fail | Mis see on |
|---|---|
| ridaelamu-B-clay-S/N/A.png, ridaelamu-B-varv-… | läänemaja B: S parkla poolt, N pargi poolt, A linnulennult; savi (hall) ja värvis |
| ridaelamu-E-clay-…, ridaelamu-E-varv-… | idamaja E, samad vaated |
| peamaja-V1-clay-N/S/A/T.png, peamaja-V1-varv-… | peahoone V1: N jõe poolt, S esiväljakult, A linnulennult kirdest, T torn ja välistrepp |
| peamaja-V3-… | peahoone V3 (nurgatorn ja kaks tiiba), samad vaated; T on edelast, sest trepp on torni lääneküljel |
| ridaelamu-B.glb, ridaelamu-E.glb, peamaja-V1.glb, peamaja-V3.glb | 3D-mudelid (glTF 2.0): ainult hooned, ilma maapinna ja puudeta; meetrites, y üles |
| prompts.md | promptid B, E ja V3 jaoks |
| ../higgsfield-juhend.md | V1 põhiprompt, värvilahendused ja viitefotod; seal nimetatud `kaagvere-clay-N.png` jne on samad pildid mis siin `peamaja-V1-clay-N.png` jne |

Alusvaated on 1600 × 900 pikslit (16:9). Aknad ja detailid on mudelis tinglikud; mahud, kõrgused ja katuse kalle on joonistelt.

## Higgsfield samm-sammult

1. Ava higgsfield.ai → Image. Vali **Nano Banana Pro** (tasuta paketis olemas, kuni 4K, kuni 14 viitepilti). Tellimusega on uuem **Nano Banana 3** (kuni 8K). Võrdluseks proovi **GPT Image 2.6 Sunburst**: see on mõeldud muudatusteks, mis jäävad lähtepildi lähedale.
2. Lisa pilt 1: värvis alusvaade (materjalid on näha) või savialus (kui tahad, et AI valiks materjali ainult prompti järgi).
3. Kleebi prompt failist `prompts.md` (B, E, V3) või `../higgsfield-juhend.md` (V1) ja lisa lõppu vaate rida.
4. Kuvasuhe **16:9** (mudel ei võta seda pildist ise), resolutsioon proovis 2K, lõpppildis 4K.
5. Kontrolli tulemust alusvaatega kõrvuti (kontrollnimekiri allpool). Kui midagi on valesti, genereeri uuesti; ühe vea parandamiseks kasuta tasulises paketis Inpaint'i.
6. Kui üks vaade on hea, lisa see teiste vaadete juurde viimaseks pildiks ja prompti lõppu: `The last attached image is a render of the same building: match its materials, colours and details exactly, but ignore any watermark or text in it; take the geometry only from image 1.`
7. Suurendamiseks kasuta täpset suurendajat (ByteDance Upscale või Topaz), mitte loovat, mis lisab detaile juurde.

Krediidid: Higgsfieldi hinnaselgituse järgi maksab Nano Banana Pro pilt 2 krediiti ja 4K pilt 4 krediiti; täpne hind on nupul „Generate“.

## Kontrollnimekiri

**Ridaelamu B:** viis ühesugust viilu, hari risti reaga; kaks korrust; must raam ja lehise süvend igas viilus; tellisportaal ja panipaiga uks igal boksil; aiaküljel suur klaas ja kolmnurkne viiluaken; rõdusid ega varikatuseid ei ole; katus valtsplekk, mitte kivimustriga.

**Ridaelamu E:** neli boksi ühe pika harja all; teisel korrusel aknad seinas, katuseaknaid ei ole; lehiselaudis; tellisportaal ja panipaiga uks igal boksil; aiaküljel terrassid, hekke ega aedu ei ole.

**Peahoone V1:** vt `../higgsfield-juhend.md` kontrollnimekiri.

**Peahoone V3:** L-kujuline: kolmekorruseline kelpkatusega torn, ida poole 4 boksi, lõuna poole 3 boksi tiib risti harjaga; välistrepp ainult torni lääneküljel; idarea boksidel jõe poole terrass ja rõdu, tiival terrassid lääne pool.

**Kõigil:** lamekatust, päikesepaneele, erksaid värve, plast- või komposiitplaate ja kivimustriga plekk-katust ei ole (eritingimuste p 5.3.4–5.3.6).

## 3D-mudel renderdusprogrammi (tee 2 ja 3)

- Failid on glTF 2.0 binaarvormingus (.glb). Mõõdud meetrites, telg y üles. Kontrollisin, et need avanevad: B 31,96 × 7,85 × 13,35 m, E 31,90 × 8,55 × 13,38 m, V1 54,0 × 12,15 × 17,7 m, V3 39,0 × 12,15 × 32,1 m (pikkus × kõrgus × sügavus koos räästaste, terrasside ja trepiga).
- Sees on hooned, aknad, uksed, tellisportaalid, terrassid, rõdud ja trepid. Maapinda, parklat ja puid ei ole: need lisab renderdaja.
- Materjalid on lihtsad värvid ja tekstuurid. Renderdusprogrammis asenda need päris materjalidega (lehis, must peitsitud laudis, valtsplekk, vana tellis, betoonsokkel).
- Twinmotion ja Blender loevad .glb faili otse. Twinmotionis muudetakse keerukamad materjalid lihtsateks; see ei mõjuta mahtu. Twinmotioni kõrgeima kvaliteediga renderdaja (path tracer) vajab Windowsis NVIDIA RTX või AMD RX 6000+ videokaarti (vähemalt 8 GB) või Macis M3 või uuemat kiipi.
- Visualiseerijale anna kaasa: GLB-fail, värvis alusvaade, prompti tekst materjalide kirjeldusena ja asendiplaan (lehed „Kaagvere idaosa“ ja „torn ja 7 boksi“).

## Kasutamine

Higgsfieldi pildid on illustratiivsed: aknad ja detailid on tehisintellekti oletus. Enne kui näitad pilti vallale või Muinsuskaitseametile, võrdle seda alusvaatega ja märgi pildile „illustratiivne“. Peahoone piltidele lisa „eeldab eritingimuste p 5.3.3 muutmist (400 m² ühe hoone kohta)“.
