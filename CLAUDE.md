# Holzdorf

Eigenes Aufbau- und Strategiespiel im Browser. Es besteht aus drei Dateien, die nebeneinander liegen müssen: `index.html` (das Spiel), `figuren.js` (Körper, Kleidung und Bewegungen der Menschen) und `tiere.js` (Pferd, Hirsch, Reh, Wolf).

## Zusammenarbeit
- Der Besitzer programmiert nicht selbst. Er beschreibt, was er will, Claude setzt es um.
- Antworte auf Deutsch, in einfacher Sprache, kurz, am liebsten als Liste. Ergebnis zuerst.
- Ist etwas unklar oder widersprüchlich: vor dem Umbau nachfragen, jeweils mit einem Vorschlag.
- Sag ehrlich, was nicht getestet wurde und was du selbst entschieden hast.

## Technik
- Reines JavaScript ohne Bauschritt. Zum Spielen `index.html` im Browser öffnen (Internet nötig, three.js r128 und die Schrift Grenze werden geladen).
- Namen und Kommentare im Code sind deutsch.
- Der Code ist nummeriert: 1 Einstellungen, 1b Texte, danach Regeln, Gegner, Eingabe, Zeichnen, Töne.
- Zahlen zum Ändern (Preise, Leben, Bauzeiten, Schwierigkeit) stehen ganz oben im Skript.
- Der Spielstand `spiel` enthält nur einfache Daten. Ändert sich sein Aufbau, `version` erhöhen (jetzt 14). Zwischen zwei Versionen dürfen Spielstände verloren gehen, innerhalb einer Version nie.
- Abschnitt 9a „Stimmung“ enthält Himmel, Sonne, Wolkenschatten, Boden, Gras, Wasser und Bildfilter. Farben und Stärken stehen dort oben in `STIMMUNG`.
- Die laufende Runde wird im Browser gespeichert (`holzdorf-spielstand`), das Tutorial nicht.
- Zielgerät ist ein iPhone 16 Pro Max. Mehrere Dateien sind erlaubt.
- Abschnitt 9b „Figuren“ zeigt die Menschen. Die Grafikkarte bewegt sie. `KLEIDUNG` und `ausruestung` legen fest, wer was trägt. Körper und Bewegungen stammen von Quaternius (CC0, frei nutzbar), Kleidung und Waffen sind selbst gebaut.
- `figuren.js` nicht von Hand ändern, sie wird erzeugt. Die Bauskripte liegen in `werkstatt/` (`figuren.py`, dann `ausgabe.py`), `tiere.py` und `ausgabe2.py` erzeugen `tiere.js`, `pferd.py` macht das Pferd. Die Pfade in den Skripten müssen angepasst werden. Die Ausgangsmodelle der Menschen (UAL1.glb, UAL2.glb, Mannequin_F.glb) liegen nicht dabei.
- Modelle für die ersten zwei Zeitalter heißen `haus_1`, `haus_2` usw., ohne Zahl gelten sie ab dem dritten, `_4` gilt für das vierte. `tausch` am Baukasten ersetzt Materialien, zum Beispiel Holz durch Stein.
- Spielregeln und Zeichnen sind getrennt: `schritt(sekunden)` rechnet ohne Bild. So lassen sich ganze Runden schnell simulieren.

## Regeln, die gelten sollen
- Ziel: Weltwunder (2000 Holz, 2000 Nahrung, 800 Stein, 400 Eisen, ab dem 4. Zeitalter) bauen und 3 Minuten halten, oder alle feindlichen Dorfzentren zerstören.
- Vier Zeitalter: Steinzeit, Frühes Mittelalter, Hochmittelalter, Spätmittelalter. Aufstieg am Dorfzentrum gegen Bezahlung und Wartezeit (`AUFSTIEG`). Gebäude sehen danach sofort und kostenlos neu aus.
- Stein gibt es ab dem 2., Eisen ab dem 3. Zeitalter. Kein Gold. Jeder Rohstoff hat sein eigenes Lager (`ANNAHME`), das Dorfzentrum nimmt alles.
- Alle Einheiten brauchen Ausbildungszeit. Jedes Gebäude hat eine eigene Warteschlange bis 15, Abbrechen gibt das Geld zurück. Höchstens 100 Leute pro Dorf.
- Einheiten stehen in `EINHEIT`, Stärken und Schwächen in `VORTEIL`: Lanzen schlagen Reiter, Reiter schlagen Schützen, Schützen schlagen Nahkämpfer, Nahkämpfer schlagen Lanzen. Rammbock und Kanone sind für Gebäude.
- Dorfbewohner greifen mit 50 % eines Nahkämpfers an und jagen mit 50 % eines Bogenschützen. Sie kämpfen nur auf Befehl, sonst fliehen sie.
- Gebäude ab dem 2.: Steinlager, Stall, Schmiede (alle Waffen und Rüstungen), Mauer und Tor. Ab dem 3.: Eisenlager, Markt, Werkstatt, Burg.
- Mauern: Anfang und Ende antippen oder ziehen. Lange Mauern bekommen von selbst ein Tor. Ab dem 3. Zeitalter sind sie aus Stein.
- Karte: Rehe und Hirsche zum Jagen, Wolfsrudel, alte Steinkreise (geben laufend Rohstoffe, wenn nur eigene Kämpfer darin stehen).
- Verbesserungen (`VERBESSERUNG`) haben Stufen je Zeitalter. Kämpfer bekommen damit alle auf einmal neue Ausrüstung.
- Ein Dorf ohne Kaserne und ohne Kämpfer ergibt sich, wenn 4 Kämpfer aus dem 2. Zeitalter oder später 20 Sekunden davorstehen (`AUFGEBEN`).
- Eine Runde soll 30 bis 40 Minuten dauern. „Mittel“ soll ein guter Spieler etwa jede zweite Runde gewinnen.
- Jeder Bewohner in Dorfzentrum (15), Turm (5) oder Burg (10) gibt 10 % einer Turmstärke dazu, im Dorfzentrum 25 %. Das Dorfzentrum schießt nur mit Bewohnern.
- Tippen auf die Wiese: unterwegs alles angreifen. Tippen auf ein Ziel: nur dieses. Doppeltippen: Rückzug.
- „In der Nähe“ heißt etwa drei Häuser weit (`IN_DER_NAEHE`).
- In der Steinzeit machen Soldaten am Dorfzentrum nur ein Viertel des Schadens.
- Jeder Gegner ist pro Runde zufällig Angreifer oder Baumeister. `friede` und `spart` bei `STUFEN` regeln, ab wann er angreift und für Aufstieg und Weltwunder spart.
- 1 bis 4 Gegner, die auch gegeneinander kämpfen. Jede Kartengröße ist mit jeder Gegnerzahl erlaubt.

## Bei jeder Änderung
- Alle Texte auf Deutsch UND Polnisch pflegen (`TEXTE.de`, `TEXTE.pl`).
- Anleitung und Tutorial anpassen, wenn sich Regeln ändern.
- Muss auf dem Handy gut bedienbar sein, ab 360 Pixel Breite.
- Vor dem Abschluss: Spiel starten, Fehlermeldungen prüfen, Tutorial einmal durchspielen.

## Später geplant
- Boote, Nebel über der Karte, Mehrspieler.
