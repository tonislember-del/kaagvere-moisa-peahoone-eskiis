# Kaagvere renderdus Blenderis: pakett visualiseerijale

Valitud lahenduste fotorealistlikud vaated: ridaelamud B ja E ning peahoone V1 ja V3.
Mudelid on eskiisi mahumudelid (glTF), mitte projekt: aknad, uksed ja detailid on tinglikud.

## Sisu

| Kaust | Mis seal on |
|---|---|
| `pildid/` | 10 renderdust, 1600 × 900, Cycles 96 proovi + OIDN müraeemaldus |
| `blend/` | iga vaate Blenderi stseen (Blender 5.2 LTS), kaamera, valgus, materjalid, muru ja puud paigas |
| `mudelid/` | 4 glTF-mudelit (ridaelamu-B, ridaelamu-E, peamaja-V1, peamaja-V3), mõõtkava 1 ühik = 1 m |
| `assets/` | kruusa- ja puutekstuurid; HDRI-taevad laadi alla eraldi (vt allpool) |
| `skript/` | `kaagvere_render.py` (stseeni ehitus), `make_jobs.py` (vaated), `jobs/` (iga vaate seaded) |

## Enne .blend-faili avamist

1. Laadi alla kaks HDRI-taevast (8K .hdr) ja pane need kausta `assets/hdri/`:
   - Dreifaltigkeitsberg: https://polyhaven.com/a/dreifaltigkeitsberg (päevavaated S ja T)
   - Meadow 2: https://polyhaven.com/a/meadow_2 (õhtuvaated N)
2. Puu mudel (Poly Haven Tree Small 02, 1K) on igasse .blend-faili sisse kirjutatud; selle tekstuurid on `assets/tree_small_02/textures/`.
3. Ava `blend/<vaade>.blend`. Kui tekstuurid on roosad: File → External Data → Find Missing Files → vali kaust `assets`.

## Vaated ja valgus

| Vaade | Kaamera | Päike |
|---|---|---|
| ridaelamu S | parkla poolt, silmade kõrgus 1,7 m | ilmakaar 200° (pärastlõuna), kõrgus 42,7° |
| ridaelamu N | aiakülg pargi poolt | 280° (õhtu), 26,9° |
| peamaja N | jõe poolt, tagaväljakult | 280°, 26,9° |
| peamaja S | esiväljakult | 200°, 42,7° |
| peamaja T | torn ja välistrepp | 200°, 42,7° |

Kaamerad on samad mis alusvaadetel (`ai/renderdus/*-varv-*.png`). Kohaliku +Y (aiakülg, jõe pool) ilmakaareks on võetud 331,5°; peahoone puhul on see kontrollimata.

## Materjalid (protseduursed, maailmakoordinaatides)

- lehise püstlaudis 145 mm, must peitsitud laudis 120 mm;
- valtsplekk grafiit, värvitud, matt, valtsi samm 520 mm;
- vana punane tellis (sissepääsude portaalid);
- mineraalkrohv grafiit (peahoone);
- betoonsokkel, klaas, grafiitraamid, terrassilaud;
- parkla: purustatud kivi (Poly Haven „Floor Pebbles 01“); kõnnitee: peen kruus („Gravel Floor 02“);
- muru: 3D-kõrred kaamera ees kuni 55 m (geomeetriasõlmed), kaugemal muru varjutaja.

Materjalid määratakse glTF-mudeli värvi järgi (`MAP` skriptis). Seinamaterjaliga kaldtahud kustutatakse, sest need langesid katuse tasapinda (ridaelamu E pööningu prisma).

## Lihtsustused, mida pildil arvesse võtta

- Maapind on tasane. Tegelikult langeb krunt jõe poole: plato u 39,5–39,9 m, terrassid u 36–37 m, Emajõgi 30,9 m (geoalus). Jõepoolne vaade on seega tegelikkuses madalamalt ülespoole.
- Puud on üks ja sama vabalitsentsiga mudel (Lõuna-Aafrika liik); Eesti pargipuud (pärn, tamm, vaher) on teistsuguse võraga.
- Kaugem taust (puud, taevas) on HDRI-fotost, mitte Kaagvere tegelik ümbrus.
- Linnulennuvaated jäid tegemata: ülevalt paistaks lõputu ühtlane muru.

## Uuesti renderdamine

```bash
blender -b --factory-startup -P skript/kaagvere_render.py -- --job skript/jobs/ridaelamu-B-S.json
```

Job-failides on absoluutsed rajad; muuda `glb`, `hdri`, `assets`, `out` ja `blend` oma masina järgi või käivita `make_jobs.py` pärast seal olevate radade muutmist.

## Litsentsid

Kõik välised varad on Poly Havenist, litsents CC0 (vaba kasutus, viidet ei nõuta):
HDRI Dreifaltigkeitsberg (Andreas Mischok), Meadow 2 (Sergej Majboroda), puu Tree Small 02 (Rico Cilliers),
tekstuurid Floor Pebbles 01 (Rob Tuytel) ja Gravel Floor 02 (Jenelle van Heerden, Dimitrios Savva).
