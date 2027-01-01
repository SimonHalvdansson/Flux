# Research notes

One file per city: `ID.md`, with the scene's ID as in `viewer/catalog.json`. There are 184 of them. They were collected on 23 and 24 December 2026,
before most of these cities were drawn or right after a first drawing, to check what had been written from memory. The directions a scene was drawn from are in
[../cities.md](../cities.md), the way to draw one is in [../drawing.md](../drawing.md).

## How to read a note

The title names the city and the view of the scene: the place where the camera stands and the compass bearing it looks along, when the note was written.
Every line is one fact, with a confidence word in front and its source behind it.

| Word | Meaning | Lines |
|---|---|---|
| confirmed | Two sources say the same. In nearly all cases they are two different websites | 224 |
| single source | One source says so, nothing contradicts it. It may still be wrong: check it if the picture depends on it | 2697 |
| uncertain | Not found, not clear, or two sources disagree. The line says what is open. The link is the page where the answer was looked for | 466 |

* `(50.7761, 6.08377 · 357° · 160 m)` stands for the coordinates of a building, its true bearing from the camera's position and its distance from there.
  `left`, `right`, `far left` or `behind camera` say where that puts it in the picture.
* "Height not found" and "unverified" are results too: that point was looked up and stayed open.
* "The script" and "the drawing" mean `tools/scene_ID.py` as it was on the day of the note. Many of these remarks have been followed since.
  Where a note and today's script differ, read the docstring of the script first: a change of side or distance may be deliberate.
  "The brief" in a few notes means the paragraph of that city in [../cities.md](../cities.md).
* "Later additions" at the end of 28 notes holds lines that were added or reworded on the last evening. Where they disagree with a line above, they are the newer ones.
* "Sites that refused access" lists pages that could not be opened. Notes without that section had none.
* The notes give facts for a drawing, not a description of the place. They say little about colours, roof pitches and ordinary houses, because sources rarely do.

## Cities without a note

These 155 cities have none. They were drawn from memory, so their bearings, heights and colours are the first thing to check when one of them is improved.
Those marked * are not in the app yet.

Aarhus, Algeciras, Alicante, Amiens, Amsterdam, Annecy, Antwerp, Arad, Athens, Augsburg, Barcelona, Bari, Belgrade, Bergen, Berlin, Bern, Bielefeld, Bilbao,
Bochum, Bologna, Bonn, Bratislava, Bremen, Brest, Brno, Bucharest, Budapest, Bydgoszcz, Bytom, Catania, Clermont-Ferrand (`clermont`), Cologne, Copenhagen,
Córdoba, Dortmund, Dresden, Duisburg, Düsseldorf, Ede *, Edinburgh, Espoo, Essen, Ferrara, Florence, Foggia, Frankfurt, Fürth *, Gdańsk, Genoa, Gothenburg,
Göttingen *, Graz, Győr *, Hamburg, Hanover, Heilbronn *, Helsinki, Huelva, Ingolstadt, Innsbruck, Jönköping, Jyväskylä, Karlsruhe, Kaunas, Kraków, Kuopio *,
Latina *, Lausanne, Le Mans (`lemans`), Leeuwarden, Leiden, Leipzig, Leiria, Limoges *, Lisbon, Ljubljana, Lleida, Łódź, London, Lublin, Lund, Lyon, Maastricht,
Madrid, Málaga, Malmö, Mannheim, Marseille, Mataró *, Milan, Miskolc, Montpellier, Munich, Münster, Murcia, Nantes, Naples, Nice, Norrköping, Novi Sad
(`novisad`), Nuremberg, Oslo, Palermo, Palma, Paris, Pécs, Pforzheim *, Pitești, Plovdiv, Poznań, Prague, Rhodes, Riga, Rome, Rotterdam, Ruse, Rybnik *,
Salamanca, Salerno, Santa Maria da Feira (`feira`), Setúbal, Seville, Sintra, Sofia, Stara Zagora (`starazagora`), Stockholm, Stuttgart, Szczecin, Tallinn,
Tarragona, The Hague (`hague`), Thessaloniki, Toulouse, Tours, Trondheim, Turin, Ulm, Umeå, Utrecht, Valencia, Varna, Vienna, Vila Nova de Famalicão
(`famalicao`), Vilnius, Volos, Warsaw, Wolfsburg *, Wrocław, Wuppertal, Würzburg, Zagreb, Zaragoza, Zielona Góra (`zielonagora`), Zürich, Zwolle *

The scenes of the collections Houses and Energy show invented places and have no notes either.

## Websites that refuse automated access

The websites below refused automated access while facts were collected. They stay off limits for tools: do not fetch, crawl or search them with a script or a
program, do not look for a mirror or an archive of their pages, and leave them out of automated web searches. Subdomains count too. If another site refuses, add
it here and use a different source. Some notes link to pages on these sites. The links are there for people who want to read on.

Pictures from the web are for looking at only. Nothing from them goes into the repository, and the composition of a scene stays our own.

```text
2018.openhouseporto.com 360cities.net 9staedte.de aachen-tourismus.de aachenerdom.de abcdef.wiki
academia-lab.com academic.ru advisor.travel aluprof.com ancient-history-sites.com anuala.ro archello.com
architectuurcentrumeindhoven.nl architizer.com archiweb.cz aroundus.com artsandculture.google.com
atlasobscura.com atomium.be aviewoncities.com baritoday.it bg.wikipedia.org bialystok.pl bing.com bordeaux-tourism.co.uk
brabantsdagblad.nl brasovcity.ro braunschweig.de braunschweigerdom.de britannica.com burgen-web.de ca.wikipedia.org campaners.com castles.nl
cataniatoday.it cfcsl.com classicistranieri.com colorline.com commons.m.wikimedia.org commons.wikimedia.org
comune.prato.it comunitatvalenciana.com construpedia.ai cope.es core.ac.uk corriere.it corrieredelmezzogiorno.corriere.it
cs.tierient.com cs.wikipedia.org culture.pl
da.wikipedia.org dbpedia.org de-academic.com de.abcdef.wiki de.linkfang.org de.m.wikipedia.org
de.wikibrief.org de.wikipedia.org de.zxc.wiki dein-nrw.de destinationuppsala.se detailedpedia.com dewiki.de
diccionario.sensagent.com dlab.epfl.ch dolnivitkovice.cz doxologia.ro dp6.nl dzieje.pl ecured.cu enciclopedia.castellscat.cat
el.wikipedia.org elperiodicodearagon.com en-academic.com en.advisor.travel en.m.wikipedia.org en.wikipedia.org es-academic.com
es.hispanopedia.com es.m.wikipedia.org es.wikiloc.com es.wikipedia.org eu.wikipedia.org
europeanheritageawards.eu euskadi.eus evoluon.dse.nl farodevigo.es fi.wikipedia.org finnisharchitecture.fi floornature.com
fr-academic.com fr.academic.ru fr.wikipedia.org france3-regions.francetvinfo.fr franco.wiki frankfurt-rhein-main.de funes.world
gallery.hungaricana.hu gasteizhoy.com gaz.wiki german-architects.com gl.wikipedia.org goodfreephotos.com
google.com.my gpsmycity.com graztourismus.at grokipedia.com hasajacezajace.com heritageoftimisoara.ro
hisour.com hr.wikipedia.org hu.wikipedia.org hurks.nl idealista.com idealista.it istockphoto.com
it.wikipedia.org italia.it jimcontent.com juliedawnfox.com kartat.tampere.fi kennis.cultureelerfgoed.nl
kiddle.co kids.kiddle.co kiel-sailing-city.de kuladig.de lansstyrelsen.se laopinioncoruna.es laopiniondemurcia.es laverdad.es
lietuva.love lifeinnorway.net
linkfang.org lonelyplanet.com lrt.lt mapcarta.com mapio.net maps.apple.com marble.nd.edu matec-conferences.org
mcid.mcah.columbia.edu merian.de monumentum.fr moravskoslezsky.denik.cz museedupatrimoine.fr museum-abteiberg.de mycityhunt.com
mycityhunt.de mycityhunt.es mycityhunt.fr mycityhunt.it napolitoday.it niedersachsen-tourism.com nina.az ninos.kiddle.co
nl.m.wikipedia.org nl.wikipedia.org no.wikipedia.org nrw-tourism.com nrw-tourismus.de openstreetmap.org
overpass-api.de paginas.fe.up.pt palatulculturii.ro pl.wikipedia.org profit.ro pt.wikipedia.org
re-thinkingthefuture.com reise.wenzlaff.de reisekumpel.ruhr riunet.upv.es ro.wikipedia.org romania-insider.com
romaniatourism.com ryo.co sardegnaturismo.it sbp.de second.wiki sensagent.com sk.wikipedia.org skyscrapercity.com slaskie.travel
soydezaragoza.es spain.info spodekkatowice.pl sr.wikipedia.org structurae.info structurae.net sv.wikipedia.org svenskakyrkan.se
tampere.fi theculturetrip.com thisiseindhoven.com tierient.com tititudorancea.com tourism.euskadi.eus ts.fi
turismoasturias.es umb.edu.pl uniper.energy unserlexikon.de upload.wikimedia.org uu.se veikkos-archiv.com
visitgreece.gr visitljubljana.com visitoslo.com visitportoandnorth.travel visitportugal.com visittampere.fi
visitverona.it vitoria-gasteiz.org vivirasturias.com wanderlog.com welcometoromania.eu wenzlaff.de
whc.unesco.org wiesbaden.de wiki2.org wikibrief.org wikidata.org wikifox.org wikimedia.org wikimili.com
wikimonde.com wikipedia.org wikivoyage.org wikiwand.com wikizero.com www.marseille.fr www.radio.bialystok.pl
wuppertal.de wz.de yadda.icm.edu.pl zabytek.pl
```
