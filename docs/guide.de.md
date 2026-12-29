<p align="center"><img width="112" alt="Symbol der Mealie Atelier Bridge: eine Brücke mit drei Bögen auf einem Teller mit sieben Abschnitten" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/brand/icon-512.png"></p>

<h1 align="center">Mealie Atelier Bridge</h1>

<p align="center"><strong>Die Home-Assistant-Integration hinter Mealie Atelier.</strong><br>Sie behält dein Mealie-Token auf dem Server und gibt den Atelier-Karten die Rezeptbearbeitung mit Backups, Schreibrechte pro Nutzer, Offline-Einkauf und den Smart Shopping Sync in eine To-do-Liste, zum Beispiel Bring!.</p>

<p align="center"><a href="../README.md">English</a> · <b>Deutsch</b></p>

<p align="center">
<a href="https://github.com/mealie-atelier/mealie-atelier-bridge/releases"><img alt="Neueste Version" src="https://img.shields.io/github/v/release/mealie-atelier/mealie-atelier-bridge?style=flat-square&color=75465d&label=Version"></a>
<a href="https://github.com/mealie-atelier/mealie-atelier-bridge/actions/workflows/validate.yml"><img alt="Prüfung der Integration" src="https://img.shields.io/github/actions/workflow/status/mealie-atelier/mealie-atelier-bridge/validate.yml?branch=main&style=flat-square&label=Pr%C3%BCfung"></a>
<a href="https://hacs.xyz"><img alt="Integration für HACS" src="https://img.shields.io/badge/HACS-Integration-41BDF5?style=flat-square"></a>
<img alt="Home Assistant 2026.10 oder neuer" src="https://img.shields.io/badge/Home%20Assistant-2026.10%2B-41BDF5?style=flat-square">
<a href="../LICENSE"><img alt="Lizenz MIT" src="https://img.shields.io/github/license/mealie-atelier/mealie-atelier-bridge?style=flat-square&label=Lizenz"></a>
<a href="https://github.com/mealie-atelier/mealie-atelier-bridge/commits/main"><img alt="Letzter Commit" src="https://img.shields.io/github/last-commit/mealie-atelier/mealie-atelier-bridge?style=flat-square&color=75465d&label=letzter%20Commit"></a>
<br>
<a href="https://github.com/mealie-recipes/mealie"><img alt="Mealie 3.x" src="https://img.shields.io/badge/Mealie-3.x-E58325?style=flat-square"></a>
<img alt="Python 3.14" src="https://img.shields.io/badge/Python-3.14-3776AB?style=flat-square&logo=python&logoColor=white">
<a href="https://github.com/astral-sh/ruff"><img alt="Codestil: Ruff" src="https://img.shields.io/badge/Codestil-ruff-D7FF64?style=flat-square"></a>
<img alt="Sprachen: Deutsch und Englisch" src="https://img.shields.io/badge/Sprachen-DE%20%C2%B7%20EN-555?style=flat-square">
<a href="https://www.youtube.com/watch?v=YHDY8Vc9wKk"><img alt="Video zur Einrichtung, 30 Minuten" src="https://img.shields.io/badge/Video-30%20min-FF0000?style=flat-square&logo=youtube&logoColor=white"></a>
<a href="https://ko-fi.com/allesautomatisch"><img alt="Auf Ko-fi unterstützen" src="https://img.shields.io/badge/Ko--fi-unterst%C3%BCtzen-FF5E5B?style=flat-square&logo=kofi&logoColor=white"></a>
<a href="https://www.youtube.com/@alles-automatisch/join"><img alt="Kanalmitglied auf YouTube werden" src="https://img.shields.io/badge/YouTube-Mitglied%20werden-FF0000?style=flat-square&logo=youtube&logoColor=white"></a>
</p>

<p align="center">
<a href="https://mealie.alles-automatisch.de"><strong>Live-Demo ausprobieren</strong></a> ·
<a href="https://alles-automatisch.de/lernen/mealie-atelier-einrichten">Anleitung zur Einrichtung</a> ·
<a href="https://github.com/mealie-atelier/mealie-atelier-cards">Atelier Cards</a> ·
<a href="https://github.com/orgs/mealie-atelier/discussions">Discussions</a> ·
<a href="#videos">Videos</a>
</p>

<p align="center"><img width="900" alt="Die Küchenübersicht von Mealie Atelier in einem Home-Assistant-Dashboard, helles Design" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/screens/de/dashboard-light.webp"></p>

Die Bridge verbindet Home Assistant mit deinem eigenen Mealie-Server. Sie übernimmt für die [Atelier Cards](https://github.com/mealie-atelier/mealie-atelier-cards) alles, wofür es einen vertrauenswürdigen Server braucht.

- **Dein Mealie-Token bleibt auf dem Server.** Es landet nie in der Karten-YAML oder im Browser.
- **Rezepte bearbeiten mit Netz.** Der Editor sichert ein Rezept, bevor er es ändert. Jeden gesicherten Stand kannst du wiederherstellen.
- **Du bestimmst, wer was ändern darf,** mit Schreibrechten pro Nutzer und einem Nur-Lesen-Modus.
- **Einkaufen ohne Empfang.** Änderungen warten auf dem Gerät und werden nachgesendet, sobald du wieder online bist.
- **Smart Shopping Sync** von einer Mealie-Liste in eine To-do-Liste von Home Assistant, zum Beispiel Bring!.

<table align="center"><tr>
<td align="center" valign="top"><img width="440" alt="Einrichtungsformular mit Mealie-Server-URL und Mealie-API-Token" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/assets/screens/de/setup.webp"><br><sub>Mealie verbinden</sub></td>
<td align="center" valign="top"><img width="440" alt="Die Mealie Atelier Bridge auf der Integrationsseite von Home Assistant" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/assets/screens/de/integration.webp"><br><sub>Die Seite der Integration</sub></td>
</tr><tr>
<td align="center" valign="top"><img width="440" alt="Sync-Regel mit ihrem Status und den Knöpfen" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/assets/screens/de/sync-status.webp"><br><sub>Der Einkaufs-Sync im Betrieb</sub></td>
<td align="center" valign="top"><img width="440" alt="Editor einer Sync-Regel mit Quellliste, Zielliste und Modus" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/assets/screens/de/sync-setup.webp"><br><sub>Eine Sync-Regel</sub></td>
</tr></table>

## Was die Bridge dazugibt

Mit der in Home Assistant eingebauten [Mealie-Integration](https://www.home-assistant.io/integrations/mealie/) können die Karten schon Rezepte anzeigen. Sie bringt außerdem To-do-Entitäten für Einkaufslisten und einfache Aktionen für den Wochenplan mit. Die Bridge ergänzt sie und ersetzt sie nicht.

| | Eingebaute Mealie-Integration | Mit der Bridge |
| --- | --- | --- |
| Rezepte, Suche und Kochmodus | ✓ | ✓ |
| Rezept- und Schrittfotos | | ✓ |
| Einkaufsliste und Wochenplan ändern | einfach | ✓ mit Rechten pro Nutzer und Offline-Nachsendung |
| Rezept-Editor mit Backups und Wiederherstellen | | ✓ |
| Schreibrechte pro Nutzer und Nur-Lesen-Modus | | ✓ |
| Offline einkaufen, sicher nachgesendet, sobald du wieder online bist | | ✓ |
| Getippte Artikel wie „250 g Nudeln“ werden durch den Parser von Mealie zu Menge, Einheit und Lebensmittel, wenn sein Ergebnis jedes getippte Wort abdeckt | in der eigenen To-do-Liste | ✓ in den Karten |
| Smart Shopping Sync in eine To-do-Liste | | ✓ |
| Einkaufslisten passend zu den gewählten Portionen | | ✓ |
| Gemeinsame Portionen beim Kochen für die ganze Familie | | ✓ |
| Küchentimer, die auch nach dem Schließen des Browsers melden | | ✓ |

## Installieren

Du brauchst Home Assistant 2026.10 oder neuer und einen Mealie-Server, den Home Assistant erreicht (empfohlen ist Mealie 3.x, getestet mit v3.31). Bridge und Karten stehen im Standardkatalog (`hacs/default`), du findest sie also über die Suche.

1. **Home-Assistant-Marketplace** (ab 2026.11): Öffne **Einstellungen → Marketplace**, Reiter **Durchstöbern** (`/marketplace/browse`), such nach **Mealie Atelier Bridge** und wähle **Installieren**. In **HACS** (bis 2026.10) suchst du danach und wählst **Herunterladen**.
2. Mach dasselbe mit **Mealie Atelier Cards**.
3. Nach der Installation über HACS oder von Hand braucht Home Assistant einen Neustart. Im Marketplace ist er in der Regel nicht nötig: Starte nur neu, wenn eine Reparatur oder der Hinweis **Neustart erforderlich** erscheint oder wenn die Bridge unter **Integration hinzufügen** fehlt.

[![Das Repository in HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mealie-atelier&repository=mealie-atelier-bridge&category=integration)

Von Hand geht es auch: Lade den Quellcode des [neuesten Release](https://github.com/mealie-atelier/mealie-atelier-bridge/releases/latest) als ZIP, entpacke es und kopiere `custom_components/mealie_atelier` in den Ordner `custom_components` deiner Konfiguration. Für die Karten legst du dann unter **Einstellungen → Dashboards → ⋮ → Ressourcen** `/local/community/mealie-atelier-cards/mealie-atelier-cards.js` als **JavaScript-Modul** an und lädst den Browser neu. Verwaltest du die Ressourcen in YAML, trägst du dieselbe Adresse mit `type: module` unter `lovelace: resources:` ein. Mehr dazu steht im [Installationskapitel der Karten](https://github.com/mealie-atelier/mealie-atelier-cards/blob/main/docs/guide/installation.md#yaml-resource) (auf Englisch).

## Schnellstart

1. **Token anlegen:** Klicke in Mealie oben in der Seitenleiste auf deinen Namen und öffne **Verwalte Deine API-Token** ([wenn die Kachel fehlt](#mealie-verbinden)).
2. **Integration hinzufügen** und dort das Token sowie die Adresse eintragen, unter der Home Assistant dein Mealie erreicht (mit Port).
3. **Karte hinzufügen:** Bearbeite ein Dashboard und füge eine **Mealie-Atelier**-Karte ein. Sie findet die Bridge von selbst.
4. **Mealie-Backup anlegen,** bevor du Rezeptänderungen ausprobierst.

[![Die Integration zu Home Assistant hinzufügen](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=mealie_atelier)

## Anleitung

| Ich will … | Abschnitt |
| --- | --- |
| loslegen | [Installieren](#installieren) · [Schnellstart](#schnellstart) |
| Mealie verbinden | [Mealie verbinden](#mealie-verbinden) |
| festlegen, wer etwas ändern darf | [Optionen und Schreibrechte](#optionen-und-schreibrechte) |
| Einkäufe nach Bring! schicken | [Smart Shopping Sync](#smart-shopping-sync) |
| wissen, was mit meinen Daten passiert | [Sicherheit](#sicherheit) |
| alles wieder entfernen | [Deinstallieren](#deinstallieren) |
| ein Problem lösen | [Wenn etwas klemmt](#wenn-etwas-klemmt) |

Die ausführlichen Anleitungen mit allen Bildschirmen stehen auf alles-automatisch.de: [Überblick](https://alles-automatisch.de/lernen/mealie-atelier), [Einrichtung](https://alles-automatisch.de/lernen/mealie-atelier-einrichten) und [Fehlerbehebung](https://alles-automatisch.de/lernen/mealie-atelier-fehlerbehebung).

## Mealie verbinden

1. Öffne **Einstellungen → Geräte & Dienste**, wähle **Integration hinzufügen** und such nach **Mealie Atelier Bridge**. Der Eintrag **Mealie** ist die eingebaute Integration.
2. Fülle das Formular **Mealie Atelier Bridge verbinden** aus:

| Feld | Was hineingehört |
| --- | --- |
| Mealie-Server-URL | Die direkte Adresse, die Home Assistant erreicht, mit `http://` oder `https://` und Port, zum Beispiel `http://192.168.1.20:9925`. Bei der Mealie-App für Home Assistant gilt Port 9090. Kein `/login`- oder `/api`-Pfad, keine Ingress-Adresse, keine Zugangsdaten in der URL. |
| Mealie-API-Token | Klicke in Mealie oben in der Seitenleiste auf deinen Namen und öffne in der Kachel **API-Token** den Eintrag **Verwalte Deine API-Token**. Fehlt die Kachel, aktiviere unter **Benutzerprofil verwalten** die Option **Erweiterte Funktionen anzeigen (API-Schlüssel, Webhooks und Datenverwaltung)**. Das Token braucht die Rechte des Kontos für das, was du nutzen willst. Es liegt im Konfigurationseintrag von Home Assistant und geht nie in die Karten-YAML oder in den Browser. |
| TLS-Zertifikat prüfen | Ist eingeschaltet. Schalte es nur bei einem selbst signierten Zertifikat in einem vertrauenswürdigen Heimnetz aus. |

Home Assistant prüft die Verbindung, bevor es speichert. Lehnt Mealie das Token später ab, fordert Home Assistant dich zur neuen Anmeldung auf. Adresse oder Token änderst du an der Integration über **Neu konfigurieren**. Ein Token eines anderen Mealie-Kontos wird dabei abgelehnt, weil Timer und Küchendaten an diesem Eintrag hängen.

Danach legst du die Karte aufs Dashboard: **Karte hinzufügen**, Reiter **Nach Karte**, Suche **Mealie Atelier**. Im Schritt **Küche verbinden** wählst du bei mehreren Verbindungen unter **Deine Mealie-Verbindung** die richtige. Die Karten nehmen von selbst zuerst die Bridge (**Datenverbindung**: **Automatisch · Atelier zuerst**). Prüfe dann Rezeptsuche, ein Rezept und den Kochmodus. Ist der Nur-Lesen-Modus aus, hake testweise einen Artikel ab.

## Optionen und Schreibrechte

Öffne an der Integration **Konfigurieren**. Die Seite heißt **Sicherheit und Bedienung**.

| Option | Was sie macht |
| --- | --- |
| Nur-Lesen-Modus | Verhindert alle Änderungen an Rezepten, Wochenplan, Einkaufslisten, Küchentimern, Journal sowie Vorrats- und Familiendaten. Er geht jedem Schreibrecht vor. Praktisch für gemeinsam genutzte Tablets, die Timer laufen dann nur auf dem Gerät. |
| Nutzer mit Schreibrecht | Begrenzt Änderungen an Einkaufslisten, Wochenplan, Bewertungen, Favoriten, Vorrats- und Familiendaten sowie die Bedienung des Sync auf die gewählten Home-Assistant-Nutzer. Leer heißt: alle. Administratoren dürfen immer schreiben. Wählst du nur Administratoren, schreiben nur sie. Rezepte bearbeiten bleibt Administratoren vorbehalten. Küchentimer und Journal sind persönlich, sie sperrt nur der Nur-Lesen-Modus. |
| Strukturierte Zutatenbearbeitung | Erlaubt Administratoren, Zutaten mit verknüpften Lebensmitteln und Einheiten zu bearbeiten. Vor jeder Änderung wird ein Backup gespeichert. |
| USDA-FoodData-Central-API-Schlüssel | Optional, kostenloser Schlüssel für die Nährwertsuche. Ein leeres Feld behält einen gespeicherten Schlüssel, **Gespeicherten USDA-Schlüssel entfernen** löscht ihn. |
| KI-API-Schlüssel (OpenAI oder Anthropic) | Optional und pro Anfrage kostenpflichtig. Schaltet Suchvorschläge für Lebensmittel, Ersatz für Zutaten und die Rezeptprüfung frei. Schlüssel mit `sk-ant-` gehen an Anthropic, alle anderen an OpenAI. Ein leeres Feld behält den Schlüssel, **Gespeicherten KI-Schlüssel entfernen** schaltet die KI aus. |
| Benachrichtigungsdienst für Timer | Optional. Ein Dienst wie `notify.mobile_app_dein_handy`, der eine Push-Nachricht schickt, wenn ein Küchentimer abläuft. Ohne ihn gibt es nur Hinweise in der App. |

## Smart Shopping Sync

Der Sync schickt, was du aus einer Mealie-Einkaufsliste brauchst, in die Liste, mit der dein Haushalt wirklich einkauft, zum Beispiel Bring! über die Integration von Home Assistant. Er läuft in Home Assistant, also auch ohne offenes Dashboard. Die Bridge fragt nie nach deinen Bring!-Zugangsdaten und spricht nie selbst mit einem Anbieter. Die eigenständige Web-App hat einen eigenen Weg zu Bring! ohne Home Assistant, siehe [Web-App der Karten](https://github.com/mealie-atelier/mealie-atelier-cards/blob/main/web/README.md) (auf Englisch).

1. Richte das Ziel zuerst über seine eigene Integration ein, damit es als To-do-Liste erscheint. Listen der eingebauten Mealie-Integration sind kein Ziel, damit nichts im Kreis läuft.
2. Als Administrator öffnest du in der Karte die **Einkaufsliste**, dann **Einkaufs-Sync** und **Sync-Regel hinzufügen**. Du wählst **Quellliste in Mealie**, **Zielliste in Home Assistant**, **Kopieren** oder **Verschieben**, wann synchronisiert wird und was mit Duplikaten passiert.
3. Prüfe die **Vorschau** und sende den ersten Stapel. Vorher synchronisiert nichts von selbst.

Danach läuft die Regel, wenn Atelier Artikel zur Liste hinzugefügt hat (Zutaten aus einem Rezept oder getippte Artikel). Mit **Auf Änderungen an anderer Stelle achten** prüft sie die Liste auch regelmäßig, standardmäßig alle 2 Minuten. Änderungen werden standardmäßig 30 Sekunden gesammelt, damit ein Rezept als ein Stapel ankommt. **Kopieren** lässt Mealie unverändert. **Verschieben** hakt einen Artikel in Mealie erst ab, wenn die Zielliste ihn bestätigt hat oder dort schon eine gleiche offene Zeile steht. Jede Regel kannst du pausieren, fortsetzen und von Hand starten. Regeln, wartende Artikel und ein kurzes Protokoll überstehen Neustarts. Löschst du eine Regel, verschwindet ihr Verlauf.

**So sieht ein Artikel im Ziel aus**

- Der Titel ist das Lebensmittel (oder die Notiz, wenn keins verknüpft ist) mit Menge und Einheit davor: `2 Zitronen`, `300 g Kartoffeln`. Eine Notiz landet in der Beschreibung, wenn das Ziel das kann, sonst in Klammern dahinter.
- Mit **Menge in die Notiz schreiben** heißt der Artikel nur `Ricotta`, die Menge steht in der Beschreibung (`250 g, Farfalle`). Das hilft bei Bring!, das Artikel am Namen erkennt. Die Option ist ausgeschaltet. Sie wirkt nur, wenn die Zielliste Notizen kann.
- Dezimalzahlen haben ein Komma, wenn Home Assistant auf Deutsch läuft. Einheiten werden nie umgerechnet und verschiedene Maße nie zusammengezählt. Freitext geht nicht verloren.
- Jeder Artikel wird über seine Mealie-ID verfolgt. Eine Umbenennung gilt deshalb als Änderung.

| Duplikate | Was passiert |
| --- | --- |
| Identische Artikel überspringen (Standard) | Eine Zeile mit gleichem Titel samt Menge, die schon offen im Ziel oder im Stapel steht, wird nicht noch einmal gesendet. Groß- und Kleinschreibung sowie Leerzeichen zählen nicht. |
| Identische Artikel überspringen und gleiche Einheiten zusammenfassen | Wie oben. Zeilen mit gleichem Lebensmittel, gleicher Notiz und gleicher Einheit in einem Stapel werden addiert. |
| Alles senden | Jeder Artikel geht raus, auch wenn er im Ziel schon steht. |

Duplikate werden am Titel erkannt. Mit **Menge in die Notiz schreiben** zählt deshalb nur der Name. Steht er im Ziel schon offen, wird die neue Menge dort nicht ergänzt. Zwei gleichnamige Zeilen desselben Stapels werden zu einem Artikel, dessen Beschreibung beide Mengen nennt (`250 g + 1 Packung`).

**Wenn etwas schiefgeht**

- Lehnt das Ziel einen Artikel ab, bleibt er in Mealie offen und gilt als fehlgeschlagen, bis du es erneut versuchst.
- Antwortet das Ziel nicht rechtzeitig, liest die Bridge erst die Zielliste, bevor sie neu sendet. Bleibt unklar, ob der Artikel ankam, wartet er auf deine Entscheidung.
- Änderst du einen gesendeten Artikel in Mealie oder löschst du einen noch nicht abgehakten, zeigt die Regel einen Konflikt. Die Zielliste wird nie von selbst geändert: Du verwirfst den Konflikt oder sendest erneut. Hatte **Verschieben** den Artikel schon abgehakt, bleibt beim Verwerfen der jetzige Stand in Mealie.
- Eine Regel läuft nie zweimal gleichzeitig. Ändert sich während eines Laufs etwas, folgt direkt ein weiterer.
- Genau einmal zustellen lässt sich bei Anbietern ohne Idempotenzschlüssel nicht versprechen. Stattdessen siehst du jede Unklarheit, sie wird abgeglichen und in Mealie wird nichts still abgehakt.

Getestet ist der Sync von Anfang bis Ende mit der Einkaufsliste von Home Assistant und mit Bring! (Mealie v3.31.0). Andere To-do-Integrationen, die Artikel hinzufügen können, sollten funktionieren. Teste sie zuerst mit einer kleinen Liste. Das Protokoll der Läufe nennt Zeit, Regel, Anzahl und Ergebnis, nie die Artikeltexte. Mehr dazu: [Home Assistant To-do-Listen](https://www.home-assistant.io/integrations/todo/), [Aktion todo.add_item](https://www.home-assistant.io/actions/todo.add_item/) und [Bring!-Integration](https://www.home-assistant.io/integrations/bring).

## Sicherheit

- Das Mealie-Token liegt im Konfigurationseintrag von Home Assistant und wird nur zwischen den Servern benutzt. Es erreicht weder die Karten-YAML noch den Browser.
- Die Bridge bietet eine feste Liste erlaubter WebSocket-Befehle, keinen offenen API-Proxy. Jeder Schreibzugriff prüft auf dem Server das Recht des Nutzers und den Nur-Lesen-Modus.
- Vor Änderungen an Name, Beschreibung, Portionen, Zutaten, Schritten und Fotos entsteht ein Backup, das du im **Versionsverlauf** des Editors wiederherstellen kannst: die neuesten 10 pro Rezept, für bis zu 200 Rezepte. Titelfotos liegen als private Dateien unter `mealie_atelier/backups/`, die neuesten 3 pro Rezept. Lässt sich das Backup nicht schreiben, ändert sich in Mealie nichts. Gespeicherte Nährwerte gehören nicht zum Backup.
- Diagnosedaten und Sync-Protokoll enthalten nie Artikeltexte oder Tokens.
- Artikeltexte gehen nur an die To-do-Integration, die du gewählt hast. Nutzt du die KI-Hilfen, gehen Zutaten und je nach Hilfe auch Rezeptname, Mengen und Kochschritte an OpenAI oder Anthropic.

Hast du eine Sicherheitslücke gefunden? Melde sie vertraulich, siehe [Sicherheitsrichtlinie](../.github/SECURITY.md).

## Deinstallieren

1. Entferne zuerst die Mealie-Atelier-Karten aus deinen Dashboards, sonst zeigt eine übrige Karte **Konfigurationsfehler**.
2. Lösche den Eintrag der Integration unter **Einstellungen → Geräte & Dienste**. Damit verschwinden auch die Rezept-Backups samt Titelfotos, die Sync-Regeln samt wartender Artikel, Vorrats- und Familiendaten, das Journal und die Küchentimer. Hast du früher einen Eintrag mit der Bridge 0.16.0 oder älter gelöscht, können dessen Titelfotos noch im Ordner `mealie_atelier/backups/` deiner Konfiguration liegen. Lösche den Ordner nur dann von Hand, wenn kein Eintrag der Bridge mehr eingerichtet ist, denn dort liegen auch die Backups eines aktuellen Eintrags.
3. Deinstalliere die Bridge und die Karten im Marketplace oder in HACS. Hast du sie von Hand installiert, entfernst du die Ressource der Karten und löschst `custom_components/mealie_atelier` und die Kartendateien.
4. Starte Home Assistant neu.

## Wenn etwas klemmt

| Was du siehst | Was hilft |
| --- | --- |
| „Mealie ist nicht erreichbar oder antwortet mit einem Fehler.“ | Fast immer die Adresse: `localhost` zeigt aus Home Assistant auf Home Assistant selbst. Bei Docker zählt der veröffentlichte Port. |
| „Authentifizierung fehlgeschlagen. Prüfe das Token.“ | Das Token ist unvollständig kopiert oder in Mealie gelöscht. Leg ein neues an. |
| Die Karte wird nicht gefunden | Browser neu laden. |
| Ein großes Foto wird abgelehnt | Erlaubt sind JPEG, PNG und WebP bis 10 MB. |
| Nach dem Update der Karten stimmen Portionen auf der Einkaufsliste nicht | Die Bridge aktualisieren: Vor 0.13.0 übergeht sie die gewählten Portionen. |

Zutaten ohne erkannte Menge (Freitext) kommen so auf die Liste, wie sie geschrieben sind. Eine alte Notizzeile mit der Menge 1 rechnet Mealie selbst mit. Wenn du um Hilfe bittest, lade die Diagnosedaten der Integration herunter. Zugangsdaten sind darin ausgeblendet. [Alle Meldungen und Lösungen](https://alles-automatisch.de/lernen/mealie-atelier-fehlerbehebung)

## Gut zu wissen

- **Sicherheit:** Es gibt eine feste Liste erlaubter Befehle, jeder Schreibzugriff wird auf dem Server geprüft, Diagnosedaten und Sync-Protokoll enthalten keine Artikeltexte oder Tokens.
- **Vor deiner Bestätigung synchronisiert nichts,** jede Regel braucht zuerst den ersten Stapel.
- **Genau einmal zustellen lässt sich nicht versprechen** für jeden To-do-Anbieter. Im Zweifel fragt die Bridge dich.
- **Beim Entfernen der Integration** werden Rezept-Backups samt Titelfotos, Sync-Regeln, Vorrats- und Familiendaten gelöscht.
- **Zusatzfunktionen brauchen einen eigenen Schlüssel:** die Nährwertsuche (USDA, kostenlos) und die KI-Hilfen (OpenAI oder Anthropic, pro Anfrage bezahlt).
- **Ein entferntes Schrittfoto** bleibt als Datei in Mealie liegen, weil Mealie (geprüft bis v3.31) keine Rezeptdateien löschen kann.

## Videos

Jeden Schritt kannst du auch auf der Seite unter dem Video nachlesen.

<table align="center"><tr>
<td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=YHDY8Vc9wKk"><img width="280" alt="Video auf YouTube, 30:23: Mealie Atelier einrichten" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/videos/video-atelier-setup.webp"></a><br><sub><b>Mealie Atelier Schritt für Schritt</b>: installieren, verbinden, jede Karte einrichten · <a href="https://alles-automatisch.de/videos/mealie-atelier-home-assistant">zum Nachlesen</a></sub></td>
<td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=pcqunIQbKbs"><img width="280" alt="Video auf YouTube, 23:40: Mealie selbst hosten: Rezepte, Essensplan, Home Assistant" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/videos/video-mealie-hosting.webp"></a><br><sub><b>Mealie selbst</b>: hosten, Rezepte aus einem Foto importieren, die eingebaute Integration · <a href="https://alles-automatisch.de/videos/mealie-rezeptverwaltung-home-assistant">zum Nachlesen</a></sub></td>
<td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=rS3B3l6ugLk"><img width="280" alt="Video auf YouTube, 17:39: HACS Erweiterungen 2026: 5 Neuheiten direkt im Marketplace" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/videos/video-marketplace.webp"></a><br><sub><b>Der Marketplace</b>: Mealie Atelier als eine von fünf neuen Erweiterungen, installiert und gestartet · <a href="https://alles-automatisch.de/videos/marketplace-erweiterungen-home-assistant">zum Nachlesen</a></sub></td>
</tr></table>

## Hilfe und Unterstützung

Fragen stellst du in den [Discussions](https://github.com/orgs/mealie-atelier/discussions), Fehler meldest du als [Issue](https://github.com/mealie-atelier/mealie-atelier-bridge/issues) und Sicherheitslücken vertraulich ([Sicherheitsrichtlinie](../.github/SECURITY.md)). Was sich je Version geändert hat, steht im [Changelog](../CHANGELOG.md). Wer mitentwickeln will, liest [CONTRIBUTING.md](../CONTRIBUTING.md).

Mealie Atelier ist kostenlos, quelloffen und unabhängig. Macht es deine Küche ein bisschen ruhiger, dann [spendier mir einen Kaffee auf Ko-fi](https://ko-fi.com/allesautomatisch), [werde Kanalmitglied](https://www.youtube.com/@alles-automatisch/join), gib dem Repository einen Stern oder zeig deine Einrichtung in [Show and tell](https://github.com/orgs/mealie-atelier/discussions/categories/show-and-tell).

Die Einzelheiten auf Englisch für alle, die tiefer schauen wollen: [Installation](INSTALLATION.md), [Smart Shopping Sync](SMART_SHOPPING_SYNC.md), [FAQ](FAQ.md) und [WebSocket-API](WEBSOCKET_API.md).

## Lizenz

[MIT](../LICENSE). Mealie Atelier ist ein inoffizieller Begleiter und gehört weder zu Mealie noch zu Home Assistant.

<p align="center"><sub>Mit Liebe gemacht von Daniel Boberg · <a href="https://alles-automatisch.de">alles-automatisch.de</a></sub></p>
