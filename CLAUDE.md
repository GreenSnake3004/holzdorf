# Holzdorf

Eigenes Aufbau- und Strategiespiel im Browser. Im Internet: https://greensnake3004.github.io/holzdorf/ (GitHub Pages, Zweig `main`; jeder Push auf `main` ist kurz danach für alle sichtbar). Es besteht aus sieben Dateien, die nebeneinander liegen müssen: `index.html` (das Spiel), `figuren.js` (Körper, Kleidung und Bewegungen der Menschen), `tiere.js` (Pferd, Hirsch, Reh, Wolf), `fotos.js`, `baeume.js`, `three.min.js` (Oberflächen) und `peerjs.min.js` (Verbindung zwischen Geräten, MIT-Lizenz, siehe `LIZENZEN.md`).

## Zusammenarbeit
- Der Besitzer programmiert nicht selbst. Er beschreibt, was er will, Claude setzt es um.
- Antworte auf Deutsch, in einfacher Sprache, kurz, am liebsten als Liste. Ergebnis zuerst.
- Ist etwas unklar oder widersprüchlich: vor dem Umbau nachfragen, jeweils mit einem Vorschlag.
- Sag ehrlich, was nicht getestet wurde und was du selbst entschieden hast.

## Technik
- Reines JavaScript ohne Bauschritt. Zum Spielen `index.html` im Browser öffnen (three.js r128 liegt als `three.min.js` daneben, auch die Schrift Grenze liegt als `schrift*.woff2` dabei; zum Start wird keine fremde Seite gebraucht).
- Namen und Kommentare im Code sind deutsch.
- Der Code ist nummeriert: 1 Einstellungen, 1b Texte, danach Regeln, Gegner, Eingabe, Zeichnen, Töne.
- Zahlen zum Ändern (Preise, Leben, Bauzeiten, Schwierigkeit) stehen ganz oben im Skript.
- Der Spielstand `spiel` enthält nur einfache Daten. Ändert sich sein Aufbau, `version` erhöhen (jetzt 19). Zwischen zwei Versionen dürfen Spielstände verloren gehen, innerhalb einer Version nie.
- Abschnitt 9a „Stimmung“ enthält Himmel, Sonne, Wolkenschatten, Boden, Gras, Wasser und Bildfilter. Farben und Stärken stehen dort oben in `STIMMUNG`.
- Die laufende Runde wird im Browser gespeichert (`holzdorf-spielstand`), das Tutorial nicht.
- Zielgerät ist ein iPhone 16 Pro Max. Mehrere Dateien sind erlaubt.
- Abschnitt 9b „Figuren“ zeigt die Menschen. Die Grafikkarte bewegt sie. `KLEIDUNG` und `ausruestung` legen fest, wer was trägt. Körper und Bewegungen stammen von Quaternius (CC0, frei nutzbar), Kleidung und Waffen sind selbst gebaut.
- `fotos.js` nicht von Hand ändern: Oberflächen aus Fotos von Poly Haven (CC0), erzeugt mit `werkstatt/fotos.py`. Fehlt ein Foto, malt das Spiel die Oberfläche selbst. Der Boden mischt die Fotos in `mitFotoErde`.
- Einstellung „Grafik“ mit drei Stufen (`grafikStufe`: 0 flüssig, 1 schön, 2 sehr schön; `stelleGrafik`, `luft.fein`). Stürzt der Aufbau ab, startet das Spiel eine Stufe einfacher. Störungen zeigt `meldeStoerung` auf Deutsch und Polnisch.
- Bildfilter (`baueFilter`): Der vierte Farbwert des Bildes ist die Entfernung. Daraus entstehen Eckenschatten, Dunst und Kameraschärfe. Durchsichtige Stoffe brauchen deshalb `schoneTiefe`.
- Unbekanntes ist ein helles Wolkenmeer (`WOLKENMEER`, Ballen in `stelleLuft`), die Farben folgen der Tageszeit. Der Bildfilter macht Tiefenunschärfe, Lichtstrahlen und Filmfarben.
- Büsche und Laubhütten benutzen dieselben Foto-Zweige wie die Bäume (`fotobusch`, `fotolaub`).
- Gras, Schilf, Blumen und Farn sind echte Halme (`halme`, nah feiner als fern), keine gekreuzten Bilder.
- `kiste` rundet Kanten von selbst (`RUNDUNG` je Material, `rund: 0` schaltet es aus).
- Wiese: `wuchs(x, y)` legt fest, wo goldenes Gras, trockener Boden, Klee und Blumen wachsen. `malWiesenkarte` färbt danach den Boden, `saeeGras` setzt die Pflanzen. Nur Anzeige, nie für Regeln nutzen.
- Bäume, Felsen, Stümpfe: echte Modelle von Poly Haven, umgebacken mit `werkstatt/baum.py`, `fels.py`, `pack.py` nach `baeume.js`. Kronen sind 128 Foto-Flächen (`fotokrone`), Stämme und Steine echte Formen (`fotostamm`, `stueck`).
- Himmel (`baueHimmel`): Wolken, Sterne und drei Bergketten entstehen im Shader und werden zuletzt gezeichnet, nur wo Himmel zu sehen ist. Außerhalb der Karte liegen felsige Hügel (`randberge`).
- Fotostoffe mit `fest(…)` brauchen das Merkmal `schnitt` (setzt `mitSchnitt` selbst). Fehlt es, sind die Modelle unsichtbar und werfen nur Schatten.
- Fenster nutzen den Stoff `glas` (`mitGlas`): tags dunkel mit Spiegelung, nachts leuchten die meisten.
- Baustellen wachsen sichtbar: Baustoffe, Gerüst, Balken, dann Wände (`baustoff`, `leiter`).
- Dorfleben (`DEKO`, Hühner, Laternen), Einstürze und Kamerafahrt sind nur Anzeige: nie in `spiel` speichern, nie in den Regeln benutzen.
- Hinter dem Startmenü läuft ein Schaudorf (`baueKulisse`, `spiel.kulisse`). Es wird nie gespeichert.
- `figuren.js` nicht von Hand ändern, sie wird erzeugt. Die Bauskripte liegen in `werkstatt/` (`figuren.py`, dann `ausgabe.py`), `tiere.py` und `ausgabe2.py` erzeugen `tiere.js`, `pferd.py` macht das Pferd. Die Pfade in den Skripten müssen angepasst werden. Die Ausgangsmodelle der Menschen (UAL1.glb, UAL2.glb, Mannequin_F.glb) liegen nicht dabei.
- Modelle für die ersten zwei Zeitalter heißen `haus_1`, `haus_2` usw., ohne Zahl gelten sie ab dem dritten, `_4` gilt für das vierte. `tausch` am Baukasten ersetzt Materialien, zum Beispiel Holz durch Stein.
- Spielregeln und Zeichnen sind getrennt: `schritt(sekunden)` rechnet ohne Bild. So lassen sich ganze Runden schnell simulieren.

## Mit Freunden spielen (Abschnitt 7b und 11)
- 2 bis 5 Menschen, freie Plätze füllt der Computer. Jeder gegen jeden oder alle Menschen zusammen gegen den Computer (`team`).
- Jedes Gerät rechnet die ganze Runde mit. Der Gastgeber zählt die Takte (0,05 s) und verteilt nur die Befehle. Alle 2 Sekunden wird eine Prüfsumme verglichen, bei Abweichung kommt der ganze Stand neu.
- Deshalb in den Regeln (Abschnitt 2 bis 7) nie `Math.random`, `Math.sin`, `Math.hypot` usw. benutzen, sondern `losen`, `sin`, `cos`, `atan2`, `asin`, `hypot`. Regeln dürfen nicht davon abhängen, wer `DU` ist.
- Die Bedienung ändert nie direkt etwas am Spiel, sondern ruft `befehl("name", …)`. Neue Knöpfe brauchen einen Eintrag in `BEFEHLE`, der alles prüft, denn er kann von einem fremden Gerät kommen.
- Freund und Feind unterscheidet nur `gegner(a, b)`. `mensch` sagt, ob ein Mensch oder der Computer ein Dorf führt.
- Fehlt jemand, wartet die Runde 60 Sekunden, dann übernimmt der Computer. Der Gastgeber kann das mit „Nicht länger warten“ abkürzen. Wer später zurückkommt, bekommt sein Dorf wieder, auch über den Einladungslink oder einen anderen Browser (dann den gerade leeren Platz).
- Schweigt der Gastgeber 30 Sekunden (oder tippt er auf „Verlassen“), übernimmt ein anderes Gerät (`uebernimm`). Es öffnet denselben Raum unter der nächsten Nummer (`gen`), der Vermittler vergibt jeden Namen nur einmal. Der alte Gastgeber sucht nach seiner Rückkehr zuerst dort (`sucheErben`, `setzeFort`) und spielt als Gast weiter. Sein eigener Platz heißt `netz.ich`, er ist nicht immer 0.
- Nach einem Neuladen geht es ohne Menü zurück in die Runde (`holzdorf-raum`, bis 15 Minuten).
- `FASSUNG` erhöhen, sobald sich Regeln oder Nachrichten ändern, damit alte und neue Seiten nicht zusammen spielen.
- Zum Testen auf dem eigenen Rechner: `?vermittler=127.0.0.1:PORT` mit einem lokalen PeerJS-Server.

## Regeln, die gelten sollen
- Ziel: Weltwunder (3000 Holz, 3000 Nahrung, 1200 Stein, 700 Eisen, ab dem 4. Zeitalter) bauen und 5 Minuten halten, oder ab dem 3. Zeitalter alle Steinkreise 5 Minuten halten (`KREIS`, abschaltbar), oder alle feindlichen Dorfzentren zerstören.
- Vier Zeitalter: Steinzeit, Frühes Mittelalter, Hochmittelalter, Spätmittelalter. Aufstieg am Dorfzentrum gegen Bezahlung und Wartezeit (`AUFSTIEG`). Gebäude sehen danach sofort und kostenlos neu aus.
- Stein gibt es ab dem 2., Eisen ab dem 3. Zeitalter. Kein Gold. Jeder Rohstoff hat sein eigenes Lager (`ANNAHME`), das Dorfzentrum nimmt alles.
- Alle Einheiten brauchen Ausbildungszeit. Jedes Gebäude hat eine eigene Warteschlange bis 15, Abbrechen gibt das Geld zurück. Höchstens 100 Leute pro Dorf.
- Einheiten stehen in `EINHEIT`, Stärken und Schwächen in `VORTEIL`: Lanzen schlagen Reiter, Reiter schlagen Schützen, Schützen schlagen Nahkämpfer, Nahkämpfer schlagen Lanzen. Rammbock und Kanone sind für Gebäude.
- Dorfbewohner greifen mit 50 % eines Nahkämpfers an und jagen mit 50 % eines Bogenschützen. Sie kämpfen nur auf Befehl, sonst fliehen sie.
- Gebäude ab dem 2.: Steinlager, Stall, Schmiede (alle Waffen und Rüstungen), Mauer und Tor. Ab dem 3.: Eisenlager, Markt, Werkstatt, Burg.
- Gebäude platzieren: Ein Finger schiebt immer die Karte, der gelbe Griff verschiebt das Gebäude, erst „Bauen“ setzt es. Danach bleibt die Vorschau offen, bis man „Abbrechen“ tippt (nicht bei Burg, Weltwunder und im Tutorial).
- Ausbildung verteilt sich von selbst auf alle gleichen Gebäude, nach der kürzesten Restzeit. Ein leeres Gebäude hilft bei der längsten Schlange aus.
- Türme kosten nur Holz. Ab dem 2. Zeitalter gibt es je Zeitalter eine Verbesserung für alle Türme (Leben, Schaden, Reichweite). Vom Zeitalter allein werden sie nicht stärker.
- Kämpfer von Menschen laufen in Formation (`spiel.trupps`): Nahkampf vorn, Schützen dahinter, Reiter außen, Belagerung hinten, Tempo wie der Langsamste. Alle folgen der Spur eines gedachten Anführers (`marschPlatz`, `aufSpur`). An Seen und Toren wird die Truppe schmal, sie bleibt nie für Nachzügler stehen. Sie löst sich vor dem Kampf auf und stellt sich danach neu. Rückzug: jeder für sich. Computergegner laufen ohne Formation.
- Sicht: Wolken (auf der Übersichtskarte schwarz) = unbekannt, grau = war schon jemand da (Gebäude wie zuletzt gesehen), farbig = Einheit oder Gebäude in der Nähe. Verbündete teilen die Sicht, ein fertiges Weltwunder sehen alle. Nicht im Tutorial. Das ist nur Anzeige (`nebel`, nicht in `spiel`), jedes Gerät merkt es sich selbst. Alles, was Feinde zeigt oder hörbar macht, muss über `sieht`, `siehtHaus`, `siehtOrt` oder `bekannteHaeuser` gehen.
- Computergegner erkunden selbst: Was sie kennen, steht in `spiel.seiten[i]` (`karte`, `dorf`, `sah`) und gehört zum Spielstand. Sie schicken Späher und greifen nur entdeckte Dörfer an (`schaueKi`, `kennt`, `erkunde`).
- Drei Völker (`VOLK`): Waldvolk (Holz, Waldläufer), Bergvolk (Stein, Eisen, Gebäude, Axtkämpfer), Steppenvolk (Nahrung, berittener Schütze). Computergegner bekommen ein zufälliges.
- Jedes Volk baut anders. Waldvolk: `MODELLE`. Bergvolk und Steppenvolk: `BERG` und `STEPPE` in Abschnitt 9a-2, je Gebäude eine Funktion `(b, z)`, z = Zeitalter 1 bis 4. Sie werden erst gebaut, wenn sie zu sehen sind (`volksModell`). Rauch, Feuer, Fahnen und Mühlenflügel gehören mit in diese Funktion (`b.rauch`, `b.feuer`, `b.fahne`, `b.zier.fluegel`). Ein neues Gebäude braucht alle drei Fassungen.
- Trachten (`tracht()`): Netze `t_wald`, `t_berg`, `t_steppe` liegen über der normalen Kleidung und kommen aus `werkstatt/trachten.py` (nach `figuren.py`, vor `ausgabe2.py`).
- Mauern laufen durch Bäume, Felsen, Felder und Steinkreise hindurch, nichts wird gefällt (`istMauerPlatz`). Endet eine Mauer an einem Haus, sperrt `baueGitter` auch den Weg dazwischen. Fällt das Haus, ist dort eine Lücke.
- Nach einem Angriff reparieren Bewohner aus der Nähe von selbst (`repariereVonSelbst`, nur bei Menschen). Ab drei Bewohnern wehrt sich eine Gruppe gegen Wölfe (`wehreWolf`), kommen Soldaten, fliehen sie.
- Neue Bewohner mit Auftrag „Nahrung“ gehen zuerst auf freie Felder, dann zu Beeren und Wild. Die kleine Zahl am Rohstoffbild oben zeigt, wie viele gerade dafür arbeiten.
- Erfahrung (`RANG`, `lerne`): Wer 3 oder 7 Gegner besiegt, bekommt einen oder zwei goldene Sterne und schlägt 12 oder 25 Prozent stärker zu.
- Heiler versorgen Verletzte und laufen in der Truppe mit. Händlerkarren (Markt, ab dem 3. Zeitalter) fahren von selbst zum Handelsplatz (`spiel.posten`); wer einen Karren zerstört, bekommt die Ladung.
- Hafen am Ufer, Fischerboote (von selbst) ab dem 2., Kriegsboote ab dem 3. Zeitalter. Boote bleiben auf ihrem See (`p.see`).
- Landschaften (`LAND`) sind zugleich die vier Jahreszeiten: `see` = Frühling (Blütenbäume), `wiese` = Sommer, `wald` = Herbstwald (buntes Laub, fallende Blätter), `winter`. Farben über `JAHR`, `JAHRESLAUB` und die Einstellung `luft.jahr`.
- Nur fürs Auge, ohne Einfluss auf die Regeln: Pfützen und nasser Boden bei Regen (`nass`), Enten auf Seen (`stelleSeeRand`), Fackeln bei Nacht (`stellePerson`), Brunnen (`b.brunnen`), Speichenräder (`b.rad`), Marktstände, Bäume vor Kämpfern werden durchsichtig.
- Feuerwerk (`feiere`) beim eigenen Aufstieg und beim Sieg. Beim Sieg kreist die Kamera im Abendrot (`abendrot`), die Auswertung kommt nach etwa 6,5 Sekunden oder beim Tippen.
- Foto-Knopf (`#foto`): nur sichtbar, wenn alles ausgeblendet ist. Handy: Teilen-Menü, sonst Herunterladen.
- Figuren gibt es in drei Stufen: nah, `_fern` und `_weit` (wird beim Laden berechnet), damit große Kämpfe flüssig bleiben.
- Dorffarbe nur als Akzent (Fahnen, Tücher, Balken: `AKZENT`) und als Ring am Boden, nicht auf Dächern.
- Sammelpunkt für neue Kämpfer, drei eigene Gruppen, Auswertung am Ende mit „Noch eine Runde“.
- Mauern: Anfang und Ende antippen, gelbe Griffe verschieben, erst „Mauer bauen“ baut. Ein Finger schiebt dabei immer die Karte. Lange Mauern bekommen von selbst ein Tor. Ab dem 3. Zeitalter sind sie aus Stein.
- Karte: Rehe und Hirsche zum Jagen, Wolfsrudel, alte Steinkreise (geben laufend Rohstoffe, wenn nur eigene Kämpfer darin stehen).
- Verbesserungen (`VERBESSERUNG`) haben Stufen je Zeitalter. Kämpfer bekommen damit alle auf einmal neue Ausrüstung.
- Ein Dorf ohne Kaserne und ohne Kämpfer ergibt sich, wenn 4 Kämpfer aus dem 2. Zeitalter oder später 20 Sekunden davorstehen (`AUFGEBEN`).
- Eine Runde soll etwa 30 Minuten dauern. „Mittel“ soll ein guter Spieler etwa jede zweite Runde gewinnen.
- Jeder Bewohner in Dorfzentrum (15), Turm (5) oder Burg (10) gibt 10 % einer Turmstärke dazu, im Dorfzentrum 25 %. Das Dorfzentrum schießt nur mit Bewohnern.
- Tippen auf die Wiese: unterwegs alles angreifen. Tippen auf ein Ziel: nur dieses. Doppeltippen: Rückzug.
- „In der Nähe“ heißt etwa drei Häuser weit (`IN_DER_NAEHE`).
- In der Steinzeit machen Soldaten am Dorfzentrum nur ein Viertel des Schadens.
- Auf „Mittel“ gelten dieselben Regeln für alle: kein Sammelbonus für Gegner (`tempo: 1`), auch kein Bonus nach verlorenen Schlachten. Nur „Schwer“ und „Sehr schwer“ sammeln schneller. Stärker werden Gegner durch klügeres Spielen.
- Zweites Dorfzentrum ab dem 3. Zeitalter (`ZENTREN_MAX`), für alle. Besiegt ist, wer kein fertiges mehr hat (`verliereZentrum`). Nach dem Verlust des ersten sehen alle das zweite. Wo ein Dorf zu Hause ist: `heimVon(seite)`, nicht `ORT`.
- Vier Stufen (`STUFEN`): Leicht, Mittel, Schwer, Sehr schwer. `raub` = Überfälle auf Sammler, `zange` = Angriff von zwei Seiten. Eine neue Stufe braucht auch einen Knopf in `seiteStufe`.
- Ereignisse (`EREIGNIS`, abschaltbar): reiche Ernte, Frost, Räuber gegen alle, Wildherde. Räuber sind `spiel.tiere` mit Typ `raeuber`.
- Steht jemand kurz vor dem Sieg, greifen ihn alle Computergegner gemeinsam an (`spiel.bund`).
- Feldzug: sechs Aufträge (`AUFTRAEGE`, `pruefeAuftrag`). Erfolge, Fortschritt und Bestenliste liegen nur auf dem Gerät (`holzdorf-merker`).
- Jeder Gegner hat pro Runde zufällig einen Plan: Krieg, Weltwunder oder Steinkreise. `friede` und `spart` bei `STUFEN` regeln, ab wann er angreift und für Aufstieg und Weltwunder spart.
- 1 bis 4 Gegner, die auch gegeneinander kämpfen. Jede Kartengröße ist mit jeder Gegnerzahl erlaubt.

## Bedienung
- Leitsatz: Nur zeigen, was gerade gebraucht wird, und kurze Wege. Vor jedem neuen Knopf prüfen, ob er in eine bestehende Leiste passt.
- Unten ist immer eine Leiste: nichts gewählt = Bauen, Ausbilden, Bewohner, Armee (`#reiter`); Leute gewählt = `#wahlLeiste` (Bilder mit Anzahl und Leben, Bewohner direkt zu einem Rohstoff schicken, Rückzug, Merken); Gebäude = `#schubHaus`.
- Links nur Zeichen, wenn etwas zu tun ist (`zeigeZeichen`), dazu freie Bewohner und gemerkte Gruppen. „Bewohner“ zeigt Freie, jede Arbeit und den Rahmen (`#schubArmee`). Eine gemerkte Gruppe löst man auf, während sie gewählt ist.
- Ab dem 2. Zeitalter haben Bauen und Ausbilden Reiter (`REITER`), in der Steinzeit nicht. Neue Gebäude und Einheiten dort eintragen, sonst sind sie unsichtbar.
- Nach dem Platzieren kommen von selbst Bauleute (`rufeBauer`, `schickeBauer`), nicht im Tutorial. Lager, Mühle und Feld (`BAUSTOFF`) bauen nur Leute, die diesen Rohstoff schon sammeln, oder Freie, sonst niemand. Alles andere bauen die Nächsten. Danach geht jeder zurück an seine Arbeit.
- Farben: Orange nur für das Wichtigste (`.wichtig`), Rot nur für Gefahr (`.gefahr`), sonst dunkel. Aktiv gewählt = hell.
- Keine Kameraknöpfe. Handy: zwei Finger. Computer: Mausrad und rechte Maustaste.
- Startmenü: `seiteStart` (Schnellstart, Allein, Feldzug, Mit Freunden, Tutorial, Erfolge), dann erst die Einstellungen (`seiteStufe`).

## Einsturz und Leistungsanzeige
- `zerlege` schneidet das echte Gebäudemodell in Balken, Bretter und Mauerstücke, `lasseFallen`/`bewegeSturz` lassen sie fallen und liegen. Nur fürs Auge, Zahl der Einstürze begrenzt, bei „flüssig“ aus.
- `messeTempo` zeigt Bilder pro Sekunde (Schalter im Startmenü).
- Unerkundetes liegt unter dem Wolkenmeer (`SCHLEIER`, `WOLKENMEER`). Außerhalb der Karte läuft das Land dort rund aus, je nachdem, wie breit der Rand erkundet ist.
- Der Himmel meldet als Tiefe 60000. Die Nachbearbeitung (`baueFilter`) behandelt alles unter 30000 als Landschaft mit Dunst.
- Leistung: Schatten und Spiegelung werden im Wechsel gemalt (`schattenDran`), die Schattenkarte misst höchstens 2560. Größere Werte haben das iPhone überlastet. Der Besitzer will nicht, dass das Spiel die Qualität von allein senkt: Schärfe und Grafikstufe ändert nur der Spieler im Menü.
- Instanzen immer über `schreibe()` und `sendeAnGrafik()` füllen, nie `needsUpdate` für ganze Puffer. Sonst gehen je Bild mehrere MB an die Grafik.
- Kein `discard` in dichten Stoffen, sonst kann die Grafik Verdecktes nicht überspringen. Baustellen und Durchscheinendes haben dafür einen eigenen Zwilling (`zwilling`, `SCHNITT`), Unentdecktes verschiebt `SCHLEIER_DING` aus dem Bild.
- Schatten sind geteilt (`teileSchatten`): Häuser und Bäume alle halbe Sekunde, Leute (`BEWEGT`) laufend darüber. Wer die Sonne für ein Foto umstellt, ruft `schattenVergessen()` auf.
- Ab `BAUMBILD.ab` sind Bäume fertige Bilder, gemalt aus den echten Bäumen (`maleBaumbilder`). Die Schatten werfen weiter die echten.
- Spiegelung (`maleSpiegel`) nur für den Ausschnitt mit entdecktem Wasser (`wasserAusschnitt`), ohne Kleinkram (`OHNE_SPIEGEL`).
- Weiches Licht (`rechneInnenlicht`): Je Bauart einmal berechnet, wie viel Himmel eine Stelle sieht, verteilt über viele Bilder. Neue Gebäudearten in `LICHTBAU` eintragen.
- Dächer bestehen aus einzelnen Schindeln (`schindelreihe`, `schindelkegel`) und Strohbündeln (`strohreihe`, `strohmantel`).
- Fotos fürs Menü immer in ein Zielbild mit sRGB malen und den Nebel nur wegrücken. Sonst bereitet die Grafik jeden Stoff doppelt vor und der Start dauert länger.
- Gras (`zeigeGras`): feine Halme nur nah an der Kamera, unter den Wolken gar keins. Neue Pflanzen auf Dreiecke prüfen, der schwerste Fall ist nah heran (`sicht.weite` unter 260).
- `waermeVor()` malt im Ladebildschirm alle Oberflächen einmal, damit es später nicht stockt.
- Verliert das Gerät die Grafik, sichert `grafikVerloren` die Runde und lädt neu, die Grafikstufe bleibt.
- `maleBilder`: je Text in `regeln` genau ein Bild, in gleicher Reihenfolge. Neuer Text heißt neues Bild.
- Ladebildschirm `#auftakt`: Er zeigt `auftakt-<land>.webp`, ein Foto aus dem Startmenü, und einen Tipp. `FESTZEIT` und `MENUELAND` stehen deshalb ganz vorn im Skript. Ändert sich das Startmenü sichtbar, die vier Bilder neu aufnehmen (430 × 932, Knöpfe aus, 900 breit, WebP 70).
- `beurteile()` schreibt am Rundenende je einen Satz zu Stärke und Schwäche. Die Sätze stehen in `urteil`, ehrlich und mit Zahlen. Im Tutorial und unter 4 Minuten erscheint nichts.
- Boden- und Wiesenkarte sind am Rand gespiegelt. Gras, Büsche und Felsen wachsen auch auf den Hügeln außerhalb der Karte.
- `strand()` legt fest, wo ein Ufer sandig ist und wo Gras und Steine bis ans Wasser reichen.
- Wetter: Regen besteht aus schmalen Streifen, nicht aus Linien, denn Linien sind auf dem Handy unsichtbar dünn. Beim Ereignis „Frost“ steigt `luft.reif`, Oberflächen mit `userData.reif` werden weiß.
- Runden beginnen mit `STARTWEITE`, das Tutorial mit 360, weil seine Pfeile darauf abgestimmt sind.
- In der Festzeit (bis 6. Januar) zeigt das Startmenü ein Winterdorf mit Festbaum (`FESTZEIT`). Ferne Bäume sind dort einfacher (`nahGenug`).

## Feldzug
- Zwölf Aufträge in drei Kapiteln stehen in `AUFTRAEGE`, Texte in `auftraege`, `geschichte` und `kapitel` (beide Sprachen, gleiche Reihenfolge).
- `id` ist der Name im Speicher des Geräts und darf sich nie ändern, auch wenn die Reihenfolge anders wird.
- Vor jedem Auftrag zeigt `seiteAuftrag` Geschichte, Ziel und Heldenwahl. Goldene Marken kommen aus `auftragsOrte()`.

## Helden
- Je Volk einer, ab dem 2. Zeitalter am Dorfzentrum, immer nur einer: `heldwald` (Pfeilregen), `heldberg` (Schildwall), `heldsteppe` (Sturmritt). Werte stehen in `HELD`.
- Wer in seiner Nähe kämpft, ist stärker (`mut`), dazu `schutz` und `eile`, solange die Kraft wirkt. Die Kraft löst `befehl("heldkraft")` aus.
- Fällt er, kann man ihn nach `HELD.weg` Sekunden wieder rufen (`seite.heldAb`).
- Neue Einheiten brauchen immer auch einen Eintrag in `GROESSE`, sonst werden Positionen ungültig.

## Alte Ruinen (`spiel.schaetze`, `SCHATZ`, `pruefeSchaetze`, `stelleRuine`)
- Zwei je Dorf in der Nähe, dazu bessere weit draußen mit Wölfen als Wache. Wer zuerst ankommt, bekommt Rohstoffe oder befreit Bewohner. Gilt für alle Dörfer gleich, im Tutorial gibt es keine.
- Der große Hort (`was: "hort"`) liegt nahe der Kartenmitte. Erst wenn der Leitwolf (`alfa`, `WOLF.leitwolf`) tot ist, bekommt der Erste 250 von allem. Computergegner holen sich Ruinen und Hort mit eigenen Trupps (`schatzZeit`).
- Kämpfer tragen Umhang oder Mantel in der Dorffarbe (`saat - 8 + VOLK_NR`), Bewohner und Heiler die Farben ihres Volkes. So bleibt Freund und Feind auch beim selben Volk erkennbar.

## Flüsse, Brücken und Berge
- Schalter `regel.gelaende` (im Menü an, im Tutorial und in Aufträgen aus). `spiel.fluss` mit Brücken, `spiel.berge` als Ellipsen; `landDaten()` rechnet daraus Regionen. `imWasser` sperrt Fluss und Berg, `drueben(a, b)` sagt, ob zwei Orte auf verschiedenen Ufern liegen.
- Beim Aufstellen der Karte bekommt jedes Ufer eigene Rohstoffe, damit niemand sofort über die Brücke muss.
- Bild: `baueFluss`, `baueBerge`, `stelleFluss`, `stelleBerge`; `hoeheVon` hebt Leute auf die Brücke.

## Bei jeder Änderung
- Alle Texte auf Deutsch UND Polnisch pflegen (`TEXTE.de`, `TEXTE.pl`).
- Anleitung und Tutorial anpassen, wenn sich Regeln ändern.
- Muss auf dem Handy gut bedienbar sein, ab 360 Pixel Breite.
- Vor dem Abschluss: Spiel starten, Fehlermeldungen prüfen, Tutorial einmal durchspielen.
- Passen alte Spielstände nicht mehr, nur `SPIELSTAND` in `index.html` erhöhen, nie die Zahl einzeln suchen. Danach Speichern und Laden testen.
- Kein Funktionsname darf in `index.html` zweimal vorkommen: Der zweite überschreibt den ersten ohne Meldung. Vor dem Hochladen prüfen.
- „Keine Fehlermeldung“ reicht nicht als Test. `werkstatt/befehle.js` und `werkstatt/knoepfe.js` prüfen, ob Sammeln, Bauen, Ausbilden, Laufen und Angreifen wirklich wirken. Das Tutorial muss den Schritt `schluss` erreichen.

## Stand 25. Dezember, abends
- **Leistungstest:** `PROBEN`, `probe`, `starteProbe()`. Schaltet einzelne Teile des Bildes kurz ab, misst und stellt alles wieder her. Start: Anzeige „Bilder pro Sekunde“ antippen. `tempoVerlauf` merkt sich alle 10 Sekunden die Werte der Runde. Nicht in Online-Runden.
- **Geschütze:** `schleuder` (3. Zeitalter) und `geschuetz` (4.) treffen Truppen, `ramme` und `kanone` Gebäude. `istGeraet`, `brichtHaeuser`. Flächenschaden kommt aus `EINHEIT[pfeil.womit]`.
- **Belagerung im Trupp:** Beginnt unterwegs ein Kampf, rücken Geschütze auf Schussweite nach, der Rammbock bleibt dicht hinter der Truppe (`folgeTrupp`).
- **Lager von selbst:** `baueLagerSelbst`, `LAGERBAU`. Gilt für Menschen und Computergegner gleich, außer bei Gegnern auf „Leicht“. Hatten es nur Menschen, gewann der Testspieler auf „Mittel“ immer. Abschaltbar im Startmenü (`lagerbauAn`, Befehl `lagerbau`).
- **Wälder:** `wald()` in `verteileNatur` setzt dichte Haine statt einzelner Baumgruppen.
- **Aufgeben:** Knopf im Startmenü, zweimal tippen, Befehl `aufgeben`, Endgrund `aufgabe`. Online kann man danach zuschauen.
- **Teuer auf dem iPhone, am Computer unsichtbar:** große Bilder kopieren (`blitFramebuffer`), Tiefe unnötig speichern. Darum setzt `baueSchattenBlatt` die festen Schatten als Fläche ein statt zu kopieren, `sparsameZiele` verwirft Tiefe und Rohbild (`ohneTiefe`), und beim Glätten wird nur die Farbe übertragen. Nicht wieder auf Kopien umstellen. Prüfen mit alt/neu-Bildern: Unterschied muss 0 sein.
- **Messung vom iPhone (25. Dezember, vor diesem Umbau):** 60 Bilder in den ersten Sekunden, nach 10 Sekunden 30, nach 20 Sekunden 21, Rechenzeit steigt dabei von 4 auf 16 ms. Nach einer Pause wieder 60. Der alte Leistungstest war durch die Reihenfolge verfälscht. Der neue misst erst Pause und Dauerlauf, dann jeden Teil gegen „alles an“ davor und danach, mit drei Bildern auf einmal.
- **Zweite Messung vom iPhone (26. Dezember, 14 Leute, 18 Bilder/s):** ohne alle Bildeffekte 45 % schneller, halb so viele Pixel 25 %, Gras 18 %, Bäume 14 %, Eckenschatten und Unschärfe 8 %, Gebäude 8 %, Leute und Schatten je 4 %. Darum malt die Szene jetzt direkt in ein einfaches Zwischenbild statt in eins mit doppeltem Speicher (MSAA), und `kante` im Schlussfilter glättet. Ob MSAA wirklich die Bremse war, zeigt erst die Zeile „mit alter Kantenglättung“ im Leistungstest. Nachteil: sehr feine Fugen (Schindeln) wirken stellenweise unterbrochen. Falls das stört: zwei leicht versetzte Bilder mischen.
- **Leistungstest, Ablauf:** 4 s Pause, 27 s Dauerlauf, 4 s Pause, 24 s mit jedem zweiten Bild, 8 s Aufwärmen mit dreifacher Last, dann die Versuche. Ohne Aufwärmen liegen die ersten Zeilen im schnellen Zustand und täuschen. „Takt“ ist eine immer gleiche Rechenaufgabe (`taktProbe`): Wird sie langsamer, hat das Handy seinen Takt gesenkt.
- **Dritte Messung vom iPhone (26. Dezember, 114 Leute, 148 Gebäude):** im Test 14 s lang 40 Bilder, im Spiel kurz davor 13. Dieselbe Szene, also senkt vermutlich das Handy nach 15 bis 20 s Volllast sein Tempo. Alle Bildeffekte 25 %, Gebäude 24 %, Spiegelung 17 %, Gras 11 %, Bäume 8 %. Die neue Kantenglättung spart 13 %.
- **Darum weniger Arbeit je Bild:** In der Spiegelung fehlen Kleinteile (`zeigeKleinteile`, `ordneStuecke`) und Häuser fern vom Wasser (`amWasser`, `merkeNasse`), sie wird jedes dritte Bild neu gemalt (bei 30 Bildern jedes zweite). Effekte brauchen 5 statt 10 Durchgänge. In `three.min.js` ist eine Stelle geändert (`hdLage`, `hdFarbe`): Punktdaten werden nur neu angemeldet, wenn sie wechseln. Beim Austausch der Bibliothek diese Änderung mitnehmen.
- **Vierte Messung (26.12.):** Das iPhone wird nach rund 18 Sekunden etwa dreimal langsamer, auch wenn es nur halb so viel zu tun hat. Pixel sind dann kaum noch der Engpass (halb so viele sparen nur 8 %), sondern Rechnen, Grafikbefehle und Dreiecke. Darum: Jedes Grasfeld hat eine eigene Hülle (`formHuelle`), sonst setzt die Grafik bei jedem Feld alle Zeiger neu. Weit weg, im Schatten und in der Spiegelung stehen einfachere Netze (`tauscheNetze`, `vergroebere`), die nach und nach entstehen; das genaue Netz liegt solange in `t.fein`. `hoehe()` merkt sich Werte (nur Anzeige). Übersichtskarte viermal, Leiste und Knöpfe zehnmal je Sekunde (`zeichneAnzeige`), nach einem Tipp sofort. Vor dem Hochladen Bilder bei `sicht.weite` 266 und 549 mit vorher vergleichen.
- **Fünfte Messung (26.12.):** Gebremst kostet ein Bild noch 36 statt 49 ms, unter 33 ms wären gleichmäßige 30 Bilder drin. Die Bremse kommt weiter nach 18 Sekunden, auch bei halber Last, ohne Ladekabel und ohne Energiemodus. Seitdem: Gras einer Art liegt in einem Stück (`zeigeGras`, `welt3d.grasfelder`) und wird nur beim Schieben, Drehen oder Zoomen neu zusammengestellt (6 statt 124 Malaufrufe). Spiegelung und Schatten nie im selben Bild (`spiegelDran`). Tageslicht nur sechsmal je Sekunde (`stimmungFaellig`). `sparsameZiele` schickt gleiche Werte nicht noch einmal. Der Leistungstest misst jetzt auch, wie schnell sich das Gerät erholt und ob es sich bei einem ganz einfachen Bild bremst. Bekannt: In `stelleStimmung` steht die Zeile mit `welt3d.klar` versehentlich hinter einem Kommentar, der Dunst rückt bei Regen darum nicht näher.
- **Sechste Messung (26.12.):** Ein ganz einfaches Bild (ohne Häuser, Bäume, Leute, Gras und Effekte) hält das iPhone dauerhaft mit 30 Bildern, obwohl der Takt gebremst bleibt. Weniger malen lohnt sich also. Größter Posten: Bildeffekte (28 %), dann Gras 13 %, Bäume 11 %. Ungeklärt: Dreimal malen je Bild (57 ms) dauerte nicht länger als einmal malen im Dauerlauf (66 ms). Darum misst der Leistungstest jetzt auch im echten Spieltempo („Im Spieltempo“, mit „dreimal malen“ und „Gerät wach halten“). Seitdem: Steht die Kamera, wechseln sich Eckenschatten/Unschärfe und Lichtschein ab (`dran` in `maleBild`), ganz fernes Gras hat weniger Halme (`ganzfern`), die Leinwand ist deckend (`alpha: false`), kleine Datenblöcke gehen ganz hinüber (Safari kopiert bei Teilstücken den Rest des Blocks). Safaris Quelltext (`RemoteGraphicsContextGL.messages.in`) zeigt, welche Aufrufe warten müssen, davon nutzt das Spiel je Bild keinen.
- **Siebte Messung (26.12.):** Die Bremse ist keine Hitze. Mitten im gebremsten Zustand (17 Bilder, Takt 15) lief nach drei Sekunden ohne Bildeffekte wieder alles mit 58 bis 60 Bildern und Takt 5 bis 9, auch das volle Bild. Nach rund 18 Sekunden vollem Bild kommt die Bremse wieder, egal ob mit 30 oder 60 Bildern. Der Leistungstest sucht darum jetzt nach einem Mittel, das sie löst (`WECKER`): Er wartet auf die Bremse, probiert ein Mittel, misst zwei Sekunden. Wirkt ein unsichtbares Mittel und erholt sich das Gerät nicht von allein, merkt er es sich (`holzdorf-wecker`), und `weckeBeiBedarf` nutzt es im Spiel. Mittel mit `sieht` (weniger Bilder, Pixel, Effekte) werden nie von allein genutzt, denn die Qualität darf nie von allein sinken.
- **Gleichmäßig 30 Bilder** (`gleichmass`, Schalter „Bewegung“ im Startmenü, vom Besitzer am 26. Dezember gewünscht, Voreinstellung an): `schleife()` lässt Bilder aus, Spielzeit und Online-Takt laufen normal weiter. Der Leistungstest misst ohne diese Grenze.
- **Falle in Testskripten:** `neuesGebaeude(seite, typ, ort)` braucht `{x, y}`. Danach `g.bau = 0; g.leben = vollesLeben(g)`, sonst brennt das Haus.
- **Neue Einheit oder neues Gebäude:** überall eintragen, auch in `GROESSE` und `KRAFT`. Am 26. Dezember fehlten Speerschleuder und Geschütz in `GROESSE`, dadurch bekamen Angreifer ungültige Orte (NaN) und das Spiel blieb nach etwa 14 Minuten stehen. Vor jedem Hochladen, das Regeln ändert: `node werkstatt/pruefe_tabellen.js 1` (und 2, 3), muss „ALLES GUT“ melden.
- **Spielschleife:** `schleife()` ruft `einBild()` auf und fängt Fehler ab, damit ein einzelner Fehler nie das Spiel anhält. `heileStand()` repariert beschädigte gespeicherte Runden.
