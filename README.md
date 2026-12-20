# Inventar und Crafting

Zwei Python-Module mit einem gemeinsamen Vertrag in
[inventory_crafting/contracts.py](inventory_crafting/contracts.py).
Das Projekt verwendet die Python-Standardbibliothek.

## Entwicklungsplan

| Aufgabe | Umfang | Stand |
| --- | --- | --- |
| Gemeinsamen Vertrag definieren | Artikel-IDs, Mengen, Kapazität, Fehler und atomarer Austausch | Definiert |
| Inventar implementieren | Mengen verwalten, Kapazität durchsetzen und Änderungen vor der Bestandsänderung validieren | Implementiert |
| Inventar verifizieren | Unit-Tests für Normalfälle, Grenzwerte und unveränderten Zustand bei Fehlern | 12 Tests bestanden |
| Crafting übernehmen | Rezepte definieren und validieren. Pro Crafting-Vorgang die Zutaten und Ergebnisse einmal gemeinsam an das Inventar übergeben. Crafting mit einem Test-Doppel für den Inventarvertrag prüfen. | Offen für spätere Übernahme |

## Gemeinsame Schnittstelle

Eine Artikel-ID ist ein nicht leerer String mit mindestens einem
Nicht-Leerraumzeichen. IDs sind case-sensitive und werden unverändert verwendet.
Mengen sind positive ganze Zahlen. Die Kapazität ist eine nichtnegative ganze
Zahl und zählt Exemplare über alle Artikel hinweg. Boolesche Werte gelten
nicht als Mengen oder Kapazität.

Der strukturelle Vertrag **InventoryPort** stellt die lesbaren Eigenschaften
**capacity** und **used** sowie **count(item)** und **apply(consume=…, produce=…)**
bereit. **count** liefert für gültige, fehlende IDs null. **apply** nimmt zwei
Zuordnungen von Artikel-IDs zu Mengen entgegen. Leere Zuordnungen sind zulässig.

Bei **apply** müssen sämtliche Zutaten bereits vor dem Vorgang verfügbar sein,
auch wenn derselbe Artikel zu den Ergebnissen gehört. Die Kapazität wird nach
Verbrauch und Produktion geprüft. Bei Erfolg werden alle Änderungen gemeinsam
wirksam. Bei einem Fehler bleiben alle Bestände unverändert.

Ungültige Eingabetypen lösen **TypeError** aus. Ungültige Werte lösen
**ValueError** aus. Bei fehlenden Zutaten folgt **InsufficientItemsError**, bei
Überschreitung der Kapazität **CapacityExceededError**. Beide fachlichen Fehler
erben von **InventoryError**.

## Architekturentscheidungen

Crafting wird ausschließlich vom gemeinsamen **InventoryPort** abhängen. Rezepte
und Crafting-Regeln liegen beim späteren Crafting-Modul. Das Inventar kennt nur
IDs, Mengen und Kapazität. Ein gemeinsamer Aufruf zum Verbrauch und zur
Produktion verhindert Teiländerungen, beispielsweise wenn das Ergebnis keinen
Platz hat. Die Prüfung gegen den Anfangsbestand verhindert, dass ein Rezept
seine eigenen Zutaten erzeugt.

## Inventar verwenden

```python
from inventory_crafting.inventory import Inventory

inventory = Inventory(capacity=10)
inventory.add("wood", 3)
inventory.remove("wood")
assert inventory.count("wood") == 2
assert inventory.used == 2
```

**add(item, quantity=1)** und **remove(item, quantity=1)** verwenden dieselben
Bestands- und Kapazitätsprüfungen wie **apply**. Der Bestand liegt im
Arbeitsspeicher. Eine Sperre schützt jede Bestandsoperation pro Instanz.

Tests aus dem Projektverzeichnis ausführen.

```powershell
python -m unittest discover -s tests -v
```

Verifiziert mit Python 3.12.10.
