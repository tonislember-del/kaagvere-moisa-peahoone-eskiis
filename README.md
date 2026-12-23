# Kaagvere mõisa peahoone ja detailplaneeringu eskiis

Eel-eskiis Kaagvere mõisa (Mõisaköögi tee 7, Kaagvere küla, Kastre vald) endise peahoone kohale ja kinnistu
detailplaneeringule. See on lähteülesanne arhitektile, mitte ehitusprojekt. Kõik mõõdud ja pinnad on arvutatud
koordinaatidest; kontrollimata eeldused on lehtedel märgitud [KONTROLLIMATA].

## Mis kus on

| Kaust või fail | Sisu |
|---|---|
| `dp2/` | Kehtivate tingimuste piires DP neli lahendust (DP-1 torn ja tiib, DP-2 mõisahoone, DP-3 mõisavilla, DP-4 mõisa ridaelamu): mudel, kontrollid, asendiplaanid, renderdused ja leht |
| `dp2/site/index.html` | Avalik DP leht koos renderdustega (`dp2/site/img/`) |
| `dp2/site3d/` | Interaktiivne 3D-vaade (three.js): `index.html` ja andmed kaustas `data/`, mille teeb `dp2/viewer3d.py` |
| `dp2/variants.py` | Krundid, hoonestusalad, teed, parkimine, valgustid ja kõigi piiride kontrollid (`assert`) |
| `dp2/siteplan.py`, `dp2/svg/` | Asendiplaanid SVG-na |
| `dp2/scene.py`, `blender/kaagvere_render_v3.py` | Blenderi stseenid ja renderdamine |
| `andmed/` | Tuletatud lähteandmed: kinnistu ja kitsenduste avalikud andmed, ET joonisest mõõdetud krundid, puud ja torud |
| `out/` | Varasemad ideevariandid, plaanid, fassaadid ja ridaelamud (HTML) |
| `ai/` | Alusvaated ja 3D-mudelid (GLB) tehisintellekti renderduste jaoks ning juhendid |
| `renderdused/` | Valitud lahenduste Blenderi renderdused (peamaja V1 ja V3, ridaelamud B ja E) |
| `blender/pakett/` | Väikesed Blenderi stseenid ja juhend (`LOEMIND.md`) |
| `*.py` juurkaustas | Varasemate eskiisiringide mudelid ja lehtede ehitajad |

## Kuidas uuesti ehitada

Vaja on Python 3 koos `shapely`, `numpy`, `Pillow` ja `scipy` pakettidega; renderdamiseks Blender 5.2 LTS.

```bash
cd dp2
python3 variants.py          # mudel ja kontrollid
python3 siteplan.py          # asendiplaanid
python3 scene.py             # Blenderi stseenid kausta dp2/jobs
python3 page.py --avalik     # avalik leht dp2/site/index.html
python3 viewer3d.py          # 3D-vaate andmed dp2/site3d/data/
```

3D-vaade loeb andmed `fetch`-iga, nii et ava see veebiserveri kaudu, näiteks `cd dp2/site3d && python3 -m http.server`.

Skriptides on absoluutne tee `/home/user/kaagvere-moisa-peahoone-eskiis`; mujal käivitamiseks muuda see ära.

## Privaatne osa

Kaust `privaatne/` ei kuulu sellesse avalikku hoidlasse (vt `.gitignore`). Seal on eraldi privaatses hoidlas:
lähtedokumendid (eritingimused, arheoloogia aruanne, geoalus), tasuvus- ja kulude arvutused, õiguslik hinnang,
läbirääkimiste materjalid ja teiste autorite fotod. Kui `privaatne/dp2/majandus.py` on olemas, ehitab
`python3 page.py` (ilma liputa `--avalik`) täislehe koos majandusega kausta `privaatne/dp2/site/`.
