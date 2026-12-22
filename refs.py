import os, re, html as H
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'gen.py'), encoding='utf-8').read()
CSS = re.search(r'CSS = """(.*?)"""', src, re.S).group(1)
FONTS = re.search(r"FONTS = '(.*?)'\n", src).group(1)

G = [
 ("A", "Elamud vee ääres vanas keskkonnas", "Kõige lähemal Kaagvere ülesandele: korterid, vesi, vana ümbrus."),
 ("B", "Elamud ajaloolises pargis või muinsuskaitsealal", "Uus elamu villa, kiriku või pargi kõrval."),
 ("C", "Viilkatus ja kivi: tänapäevane vormikeel vanas linnas", "Ei ole kõik elamud; näitavad mahtu, katust ja materjali."),
 ("D", "Uus maja vanadel müüridel", "Kaagveres on alles keldrimüürid, osa mõisaaegsed."),
 ("E", "Uus maht mõisa kõrval", "Muuseumid, mitte elamud; näitavad, kuidas uus ei võistle vanaga."),
]
# (grupp, nimi, koht, arhitekt, aasta, mis see on, mida Kaagverre võtta, miks ei pruugi sobida, url, allikas)
R = [
 ("A","Krøyers Plads","Kopenhaagen, Taani","Cobe ja Vilhelm Lauritzen Architects","2011–2016",
  "Kolm korterelamut siselinna sadamakail vanade laohoonete reas. Viis varasemat projekti lükati tagasi; see võeti vastu, sest võtab üle laohoone tüübi: otsaviilud vee poole, eri kõrgused.",
  "Eri kõrgusega viilud ühes reas on sama mõte mis Teie joonisel. Näitab, et vaidlusalune vana koht võtab vastu tuntud tüübi uue tõlgenduse.",
  "20 000 m², Kaagvere maht on umbes kakskümmend korda väiksem.",
  "https://cobe.dk/projects/kroeyers-plads","cobe.dk"),
 ("A","Paper Island (Papirøen)","Kopenhaagen, Taani","Cobe","2016–2025",
  "Endise paberilao saar siselinna sadamas. Avalikud hallid all, nende peal korterid, hotell ja üliõpilaselamu; mahud on tõlgitud ümbruse laohoonetest.",
  "Viilkatuste rida kui üks tervik: mitu katust, üks maja.",
  "45 000 m², linnakvartal, mitte maja pargis.",
  "https://cobe.dk/projects/paper-island","cobe.dk"),
 ("A","Riverview","Gdańsk, Poola","APA Wojciechowski Architects","2020",
  "Seitse korterelamut jõe ääres muinsuskaitsealal. Lihtsad lamedad keraamilised katusekivid, puitaknad, puiduga kaetud rõdud ja terrassid; hansaarhitektuuri tõlgendus ilma kopeerimata.",
  "Otsene eeskuju: viilkatus, kivi, puidust rõdud jõe poole, muinsuskaitse nõuded täidetud.",
  "Linnaline tihedus: seitse maja, 14 593 m².",
  "https://www.simonprize.org/work2022/riverview/sheet","simonprize.org, apa.com.pl"),
 ("A","The Malings","Newcastle upon Tyne, Inglismaa","Ash Sakula Architects","Housing Design Awards 2016 peavõit",
  "76 kodu jõeorus endisel tööstusalal: 51 korterit ja 25 maja. Igal kodul on oma välisuks tänavalt, ilma liftide, ühiste trepikodade ja koridorideta. Kohalik tellis.",
  "Hübriidi eeskuju: korterid ja boksid ühes mahus, igaühel oma uks. Müüdi välja enne valmimist.",
  "Tihe linnatänav, mitte üks väärikas maht.",
  "https://www.ashsak.com/projects/malings-2","ashsak.com, hdawards.org"),
 ("A","Bath Riverside","Bath, Inglismaa","Feilden Clegg Bradley Studios (üldplaan), Holder Mathias Architects","esimesed kodud 2011",
  "Elamukvartal Avoni jõe ääres UNESCO maailmapärandi linna kõrval. Fassaadid kohalikust Bathi kivist, et sobituda linna taustaga; jõekallas avati uuesti rahvale.",
  "Kohalik materjal kui peamine sobitamise vahend. Kaagveres vastaks sellele maakivi, millest on vanemad keldrimüürid (ET lk 11).",
  "Suur arendus (kuni 2 281 kodu).",
  "https://hdawards.org/scheme/bath-riverside","hdawards.org"),
 ("A","Kalaranna kvartal","Tallinn","Kadarik Tüür Arhitektid (Mihkel Tüür, Ott Kadarik)","I etapp u 2022",
  "12 elamut vanalinna ja kesklinna piiril mere ääres, oma rannaga. Lahendus tuleb arhitektuurivõistluse võidutööst.",
  "Eesti näide ja Eesti ehitushinnad; saab kohapeal üle vaadata.",
  "Rõdude lahendust ma allikatest ei kontrollinud [KONTROLLIMATA]. Suur kvartal.",
  "https://ajakirimaja.ee/kalaranna-kvartal-uks-samm-tagasi-kaks-edasi","ajakirimaja.ee, prokapital.com"),
 ("B","Patumbah-Park","Zürich, Šveits","Miller & Maranta","valmis 2013",
  "Kaks elamut 1880. aastate Villa Patumbah pargi servades. Ühes 18 suurt ühetasapinnalist korterit lodžadega pargi poole; teises ridaelamu tüüpi korterid, seitsmel kümnest oma välisuks.",
  "Kõige täpsem vaste Teie hübriidile: korterid ja oma uksega boksid villa pargis, pargi sügavus säilitatud.",
  "Lamekatus ja betoonfassaad; ET nõuab viil- või kelpkatust.",
  "https://www.swiss-arc.ch/de/projekt/wohnungen-im-patumbah-park-zuerich/13188287","swiss-arc.ch, archello.com"),
 ("B","Wohnhaus Schwarzpark","Basel, Šveits","Miller & Maranta","2001–2004",
  "Korterelamu endise Villa Schwarzi pargi servas. Maja on tõmmatud pargi nurka, et park jääks vabaks; murtud põhiplaan suunab kõik korterid parki. Suured aknad ja lodžad.",
  "Kuidas panna maja nii, et park jääb terveks ja iga korter näeb seda.",
  "Kaheksa korrust ja lamekatus: mahult Kaagverre ei sobi.",
  "https://www.beton.org/betonbau/architektur/objektdatenbank/objekt-details/wohnhaus-schwarzpark-baselch","beton.org, bs.ch"),
 ("B","Accordia","Cambridge, Inglismaa","Feilden Clegg Bradley Studios, Alison Brooks Architects, Maccreanor Lavington","Stirlingi preemia 2008",
  "378 kodu. Selle sees eri tüübid: paarismajad, viiekorruseline kümne korteriga punktmaja ja 21 korteriga maja oja ääres, kus korterid ja kahetasandilised korterid on segamini.",
  "Eri korteritüüpide segamine ühes majas; esimene elamuarendus, mis sai Stirlingi preemia.",
  "Suur ala, mitte üks maja.",
  "https://alisonbrooksarchitects.com/project/accordia","alisonbrooksarchitects.com"),
 ("B","Timekeepers Square","Salford, Inglismaa","Buttress","2017",
  "36 ridamaja muinsuskaitsealal, II* kategooria kaitsealuse kiriku kõrval. Võtab Georgia-aegsete ridamajade kõrguse ja rütmi; akende ja uste sügavad põsed annavad siledale tellisseinale reljeefi.",
  "Sama võte mis Teie Lutsu tänava näitel: tellis, vertikaalne rütm, sügavad tumedad avad.",
  "Ainult ridamajad, kortereid ei ole.",
  "https://buttress.net/projects/timekeepers-square","buttress.net"),
 ("B","Goldsmith Street","Norwich, Inglismaa","Mikhail Riches ja Cathy Hawley","Stirlingi preemia 2019",
  "Umbes 100 munitsipaalkodu seitsmes ridamajas. Mustad glasuuritud katusekivid lähevad katuselt seinale; asümmeetriline katuseprofiil laseb valgust tänavale.",
  "Ehitatav ja odav, aga auhinnatud: lihtne viilkatus ja üks hea detail. Asümmeetriline katus sobib põhjapoolse jõevaatega.",
  "Ei ole muinsuskaitseline keskkond.",
  "https://www.riba.org/explore/competitions/goldsmith-street-norwich","riba.org"),
 ("C","Kannikegården","Ribe, Taani","Lundgaard & Tranberg Arkitekter","2015–2016",
  "Koguduse maja toomkiriku vastas. Üks piklik viilkatusega maht, katus ja seinad samadest suurtest käsitsi tehtud tellisplaatidest; maht kitseneb ja katus on viltu lõigatud naabrite pärast. Klaasist esimese korruse all 12. sajandi kloostri varemed.",
  "Viltu lõigatud hari on Teie variandi 4 (Langev hari) lähim ehitatud sugulane. Varemed on nähtavad maja all.",
  "998 m² büroo ja saal, mitte elamu; eritellimusel kivi on kallis.",
  "https://www.ltarkitekter.dk/kannikegarden-da","ltarkitekter.dk, eumiesawards.com"),
 ("C","Gründungsviertel, Braunstraße 24–28","Lübeck, Saksamaa","Stricker Architekten","2018–2019",
  "Sõjas hävinud kaupmeeste kvartal ehitati uuesti vanadele kruntidele. Need kolm kõrvuti otsaviiluga maja on eri materjalist (pikk tellis, krohv, lubjatud kivi); sees 12 korterit suurusega 45–120 m².",
  "Mõõtkavalt Kaagverele lähim: kolm viilu, 12 korterit, sarnased korterisuurused.",
  "Tänavaäärne kinnine hoonestus, rõdusid tänava poole ei ole.",
  "https://stricker-architekten.de/projekt/gruendungsviertel-luebeck/","stricker-architekten.de"),
 ("C","Kunstmuseum Ravensburg","Ravensburg, Saksamaa","Lederer Ragnarsdóttir Oei","2013",
  "Muuseum vanalinna servas. Fassaad korduvkasutatud vanast tellisest, nii et maja mõjub esimesel pilgul tuttavana; alles teisel pilgul uuena.",
  "Vana tellise korduvkasutus. Kaagveres võiks sama teha lammutatud hoonete kiviga, kui seda on alles [KONTROLLIMATA].",
  "Muuseum, võlvkatus, väikesed aknad.",
  "https://ledererragnarsdottir.de/de/work/kunstmuseum-ravensburg","ledererragnarsdottir.de"),
 ("C","Am Kupfergraben 10","Berliin, Saksamaa","David Chipperfield Architects","2003–2007",
  "Galeriimaja Muuseumisaare vastas kanali ääres, sõjas hävinud maja jalajäljel. Võtab naabrite kõrgused, aga ei jäljenda neid.",
  "Põhimõte «vana jalajälg, uus keel», mida ka MKA 31.01.2025 otsus Kaagveres eelistab.",
  "Lamekatus, linnamaja, 2 000 m².",
  "https://davidchipperfield.com/projects/am-kupfergraben-10","davidchipperfield.com"),
 ("D","Astley Castle","Warwickshire, Inglismaa","Witherford Watson Mann","2007–2012, Stirlingi preemia 2013",
  "1978. aastal põlenud kindlustatud mõisamaja varemetesse ehitatud elumaja. Uued tellisseinad ja sillused seovad vanad müürid kokku; osa ruume jäeti katuseta õuedeks.",
  "Uus müür kasvab vanast välja ja vahe jääb näha. Sama saaks teha Kaagvere keldrimüüridega sokli tasandil.",
  "285 m² puhkemaja; müüride sidumine on käsitöö ja kallis.",
  "http://wwmarchitects.co.uk/projects/astley-castle","wwmarchitects.co.uk, landmarktrust.org.uk"),
 ("D","Kolumba","Köln, Saksamaa","Peter Zumthor","1997–2007",
  "Muuseum sõjas hävinud gooti kiriku varemetel. Võtab üle vana põhiplaani ja ehitab müürijäänustele edasi; hall tellis liitub vana kiviga ilma vuugita. Õhku ja valgust läbi laskev «filtermüür» katab väljakaevamisi.",
  "Kõige tuntum näide vanale müürile edasi ehitamisest.",
  "Muuseumi eelarve ja eritellimusel kivi; elamule liiga kallis.",
  "https://www.kolumba.de/?artikle=61&cat_select=1&category=14&language=eng","kolumba.de"),
 ("D","Hambacher Schloss","Neustadt an der Weinstraße, Saksamaa","Max Dudler","2005–2018",
  "Lossi kõrvale ehitatud restoran ja külastusmaja. Restoran jätkab vana kaitsemüüri; külastusmaja on lihtne arhetüüpne viilkatusega maja. Mõlemad samast kohalikust kollasest liivakivist nagu loss.",
  "Kõrvalhoone hierarhia: uus on selgelt madalam ja lihtsam kui peahoone, sama kivi. Sobib valitsejamaja poolsele madalale otsale.",
  "Kaagveres peahoonet ei ole; uus maja peab ise olema peahoone.",
  "https://www.maxdudler.de/de/projekte/hambacher-schloss","maxdudler.de"),
 ("E","Gösta paviljon, Serlachiuse muuseum","Mänttä, Soome","MX_SI (Mendoza, Partida, Bezan) ja Huttunen-Lipasti-Pakkanen","avati 2014",
  "Joenniemi mõisa (1935) kõrvale ehitatud 5 700 m² muuseum. Uus maht on mõisast suurem, aga asetatud tahapoole, paralleelselt teljega maja, aia ja järve vahel, nii et mõis jääb peategelaseks. Liimpuitraamid ja kuuselaudis.",
  "Telg maja, aia ja vee vahel jääb vabaks, uus maht seisab selle kõrval. Kaagveres on sama telg esiväljakult Emajõele.",
  "Muuseum; Kaagveres vana peahoonet enam ei ole.",
  "https://mendozapartida.com/project/serlachius-museum-gosta-pavilion","mendozapartida.com, finnisharchitecture.fi"),
 ("E","Fuglsang Kunstmuseum","Lolland, Taani","Tony Fretton Architects","2008",
  "Kunstimuuseum Fuglsangi mõisa maadel, vaatega üle põldude mereäärsele kaitsealale. Stirlingi preemia nominent 2009.",
  "Madal rahulik maht mõisaansamblis, mis avaneb maastikule.",
  "Mahu kirjeldust allikas ei anna; vaadake pilte. Muuseum, lamekatus [KONTROLLIMATA].",
  "https://tonyfretton.com/project_pdfs/223_Fuglsang.pdf","tonyfretton.com"),
]
assert len(R) == 20
e = H.escape
out = []
n = 0
for gk, gname, gnote in G:
    out.append('<h2>%s. %s</h2><p class="lede">%s</p><div class="refs">' % (gk, e(gname), e(gnote)))
    for r in [x for x in R if x[0] == gk]:
        n += 1
        out.append(
          '<article class="ref" id="r%d"><header><label class="pick"><input type="checkbox" data-n="%d" data-name="%s"> meeldib</label>'
          '<span class="num">%02d</span><h3>%s</h3><p class="meta">%s<br>%s · %s</p></header>'
          '<p>%s</p><p><b>Mida Kaagverre võtta.</b> %s</p><p class="warn-t"><b>Miks ei pruugi sobida.</b> %s</p>'
          '<p class="src"><a href="%s" target="_blank" rel="noopener">Pildid ja kirjeldus ↗</a> <span>allikas: %s</span></p></article>'
          % (n, n, e(r[1]), n, e(r[1]), e(r[2]), e(r[3]), e(r[4]), e(r[5]), e(r[6]), e(r[7]), e(r[8]), e(r[9])))
    out.append('</div>')
assert n == 20
extra = """
h3{margin:2px 0 4px}a{color:var(--accent)}
.refs{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px;margin:10px 0 26px}
.ref{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:14px 16px;position:relative}
.ref.on{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent) inset}
.ref p{margin:8px 0;font-size:14px;line-height:1.5}
.ref .num{font-family:var(--f-mono);color:var(--muted);font-size:12px}
.ref .meta{color:var(--muted);font-size:13px;margin:0}
.ref .warn-t{color:var(--muted)}
.ref .src{font-size:13px}.ref .src span{color:var(--muted);margin-left:8px}
.pick{float:right;font-size:13px;cursor:pointer;user-select:none;border:1px solid var(--line);border-radius:999px;padding:3px 10px}
.pick input{vertical-align:-2px;margin-right:4px}
#bar{position:sticky;bottom:0;background:var(--surface);border-top:1px solid var(--line);padding:10px 14px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;font-size:14px}
#bar output{font-family:var(--f-mono);flex:1;min-width:200px}
#bar button{font:inherit;padding:6px 14px;border:1px solid var(--line);border-radius:4px;background:var(--bg);color:var(--ink);cursor:pointer}
"""
js = """
<script>
(function(){var KEY='kaagvere-refs';var o=document.getElementById('sel');var boxes=[].slice.call(document.querySelectorAll('.pick input'));
var saved=[];try{saved=JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){}
function upd(){var s=boxes.filter(function(b){return b.checked});boxes.forEach(function(b){b.closest('.ref').classList.toggle('on',b.checked)});
o.textContent=s.length?('Meeldivad: '+s.map(function(b){return b.dataset.n+' '+b.dataset.name}).join('; ')):'Midagi ei ole valitud';
try{localStorage.setItem(KEY,JSON.stringify(s.map(function(b){return b.dataset.n})))}catch(e){}}
boxes.forEach(function(b){if(saved.indexOf(b.dataset.n)>=0)b.checked=true;b.addEventListener('change',upd)});upd();
document.getElementById('copy').addEventListener('click',function(){var t=o.textContent;var btn=this;
function ok(){btn.textContent='Kopeeritud';setTimeout(function(){btn.textContent='Kopeeri valik'},1500)}
if(navigator.clipboard){navigator.clipboard.writeText(t).then(ok,function(){window.prompt('Kopeeri:',t)})}else{window.prompt('Kopeeri:',t)}});})();
</script>"""
title = 'Kaagvere peahoone: 20 eeskuju'
search = 'Kaagvere mõisa peahoone eeskujud: 20 näidet uuest arhitektuurist vanas keskkonnas, valikuleht'
intro = ('<p class="lede">Kakskümmend ehitatud näidet uuest majast vanas keskkonnas. Märkige need, mis meeldivad, ja saatke valik vestlusesse; '
         'selle põhjal joonistan kaks uut varianti variantide 3 (Torn ja rida) ja 4 (Langev hari) kõrvale.</p>'
         '<p class="note"><b>Pilte lehel ei ole.</b> Fotod on fotograafide omad ja vabalt kasutatavaid pilte ei õnnestunud alla laadida. '
         'Iga näite juures on link arhitekti või auhinna lehele, kus pildid on. Arhitekt, koht ja aasta on võetud lingitud allikatest; '
         'hinnang «mida võtta» ja «miks ei pruugi sobida» on minu oma.</p>'
         '<p class="note"><b>Arvestage valides.</b> Elamuid on 20-st 11, vee ääres neist 6. Ülejäänud üheksa on muuseumid ja ühiskondlikud hooned, mis näitavad mahtu, '
         'materjali ja vana müüri kasutamist, mitte korterit ega rõdu. Kaagveres on jõgi põhjas, nii et jõepoolne rõdu on varjus; '
         'ühegi näite puhul ei ole see nii lahendatud, et saaks otse üle võtta [KONTROLLIMATA].</p>')
html = ('<!DOCTYPE html>\n<html lang="et"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s</title>\n<meta name="claude:search" content="%s">\n%s<style>%s\n%s</style></head>\n<body><main><h1>%s</h1>%s%s</main>'
        '<div id="bar"><output id="sel"></output><button id="copy" type="button">Kopeeri valik</button></div>%s</body></html>'
        % (title, search, FONTS, CSS, extra, title, intro, ''.join(out), js))
open(os.path.join(HERE, 'out', '8-eeskujud.html'), 'w', encoding='utf-8').write(html)
print(len(html), sum(1 for r in R if r[0] in 'AB'), sum(1 for r in R if r[0]=='A'))
