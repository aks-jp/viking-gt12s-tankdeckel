# Tankdeckel für den Rasentraktor Viking GT 12 S

3D-druckbarer Ersatz für einen gebrochenen Tankdeckel, mit Testring für die Passung und parametrischem Generator in Python.

*English: 3D-printable replacement fuel cap for the Viking GT 12 S lawn tractor. Print the test ring first, use fuel-resistant nylon (PA), add an NBR/FKM gasket and keep the vent hole open. Use at your own risk.*

![Deckel von oben und von unten](bilder/vorschau.png)

> [!WARNING]
> Dieses Teil verschließt einen Benzintank. Es ist ein privater Nachbau ohne Zulassung und ohne Langzeittest. Lies vor dem Einsatz den Abschnitt [Sicherheit](#sicherheit).

## Status

- Das Gewinde wurde an einem Viking GT 12 S erprobt und passt.
- Der erprobte Deckel ist aus PETG gedruckt und schließt korrekt. Getestet wurde er bisher nur ohne Dichtung.
- Endgültiges Material ist Nylon (PA). PETG dient nur als Übergang. Ein Deckel aus PA ist noch nicht erprobt.
- Nicht belegt sind Dichtheit und Haltbarkeit über längere Zeit.
- Ob andere Baujahre oder Modelle denselben Tankstutzen haben, ist nicht bekannt. Drucke deshalb immer zuerst den Testring.

## Dateien

| Datei | Zweck |
|---|---|
| [`modell/testring.3mf`](modell/testring.3mf) | Ring mit demselben Gewinde, zum Prüfen der Passung |
| [`modell/tankdeckel.3mf`](modell/tankdeckel.3mf) | Der fertige Deckel |
| `modell/*.stl` | Dieselben Teile als STL |
| [`src/tankdeckel.py`](src/tankdeckel.py) | Generator für eigene Maße |

Die 3MF-Dateien enthalten nur die Geometrie, kein Druckerprofil. Sie sind für ein Druckbett mit 256 × 256 mm mittig platziert, zum Beispiel für den Bambu Lab P1S.

## Maße

![Schnittzeichnung mit Maßen](bilder/masszeichnung.png)

| Maß | Wert |
|---|---|
| Außendurchmesser | 45,4 mm |
| Höhe | 30 mm |
| Innendurchmesser an den Gewindestegen | 38,6 mm |
| Innendurchmesser im Gewindegrund | 41,0 mm |
| Steigung | 4,23 mm, rechtsgängig, 1,75 Umdrehungen |
| Tiefe vom Rand bis zur Dichtfläche | 16 mm |
| Entlüftungsbohrung | 1,6 mm |

Die Steigung ist nicht am Original gemessen, sondern geschätzt. Das kurze Gewinde hat genug Spiel, um kleine Abweichungen auszugleichen.

## Aufbau

- **Entlüftung:** Luft strömt durch die seitliche Bohrung in eine Kammer und von dort durch eine 2-mm-Bohrung in den Tank. So entsteht kein Unterdruck.
- **Schwallschutz:** Die beiden Bohrungen liegen versetzt. Benzin, das in die Kammer schwappt, läuft über den Trichter zurück in den Tank.
- **Druck ohne Stützen:** Alle größeren Überhänge haben etwa 45° oder weniger Neigung zur Senkrechten.
- **Dichtung:** Der Deckel dichtet nur mit einer eingelegten Flachdichtung.

## Drucken

1. **Testring drucken**, Skalierung 100 %. Er muss sich leicht aufschrauben lassen und beim Ziehen halten.
2. **Deckel drucken**, wenn der Ring passt. Die Ausrichtung beibehalten: Schrift nach unten auf das Druckbett.

| Einstellung | Empfehlung |
|---|---|
| Material | Nylon (PA), gut getrocknet |
| Schichthöhe | 0,2 mm |
| Wände | 5–6 |
| Infill | 100 % |
| Stützen | keine |

PLA, ABS und ASA sind für Benzin nicht geeignet. PETG ist höchstens eine Übergangslösung. Für den Testring reicht jedes Material.

## Montage

1. Flachdichtung aus NBR oder FKM einlegen, etwa 39 × 28 × 3 mm.
2. Prüfen, dass die Entlüftungsbohrung frei ist.
3. Deckel handfest anziehen. In den Griffmulden ist die Wand nur etwa 1,5 mm dick.

## Sicherheit

- Benzin und seine Dämpfe sind leicht entzündlich. Arbeite draußen oder gut belüftet, bei kaltem Motor und ohne Funken oder offene Flammen.
- Gedruckte Teile können zwischen den Schichten undicht sein. Prüfe den Deckel vor dem ersten Einsatz auf Dichtheit.
- Kontrolliere ihn regelmäßig auf Risse, Quellung und Benzingeruch und ersetze ihn beim ersten Anzeichen.
- Verschließe die Entlüftungsbohrung nie.
- Ein passender Kaufdeckel ist auf Dauer die sicherere Lösung. Nachbau und Nutzung erfolgen auf eigene Gefahr.

## Eigene Maße

Benötigt Python 3.12 oder neuer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# erprobte Größe neu erzeugen
python src/tankdeckel.py

# andere Größe, Ausgabe nach build/
python src/tankdeckel.py --steg 38.0 --aussen 45.0 --label A --out build
```

`--steg` ist der Innendurchmesser an den Gewindestegen, `--aussen` der Außendurchmesser. Steigung, Höhe und weitere Maße stehen als Konstanten am Anfang des Skripts.

| So verhält sich der Testring | Anpassung |
|---|---|
| Geht nicht über das Gewinde | `--steg` und `--aussen` vergrößern |
| Rutscht ohne Widerstand darüber | `--steg` und `--aussen` verkleinern |
| Fasst und klemmt nach einer halben Umdrehung | `STEIGUNG` anpassen |

## Lizenz

© 2026 Justin Preuß

- Code in `src/`: [MIT](LICENSE)
- Modelle in `modell/` und Bilder in `bilder/`: [CC BY-NC 4.0](LICENSE-MODELL). Nutzung und Bearbeitung mit Namensnennung, nicht für gewerbliche Zwecke.

## Hinweis

Dies ist ein privates Projekt ohne Verbindung zu VIKING oder STIHL. Marken- und Modellnamen dienen nur dazu, das passende Gerät zu benennen.
