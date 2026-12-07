<p align="center"><img src="https://raw.githubusercontent.com/smartify-your-home/smartify-person-detection/main/images/logo.png" alt="smartify Person Detection" width="420"></p>

# Smartify Person Detection

> **YOLOX-Teststand 1.8.0-beta.1:** separat vom regulären App-Store-Repository. Test-Repository: `https://github.com/smartify-your-home/smartify-person-detection#test/yolox-1.8.0-beta.1`. Das Original 1.7.0 bleibt auf main. Vor Test ein Backup erstellen, Original-App stoppen und Autostart/Watchdog deaktivieren, Einstellungen in der separaten Test-App übernehmen (keine automatische /data-Migration), erst dann starten. Keine parallelen Instanzen mit denselben MQTT-IDs und Pfaden. Rückkehr: Test-App stoppen und Autostart deaktivieren, Original-App wieder starten. Die Testversion ist nicht für Kunden freigegeben. Keine Aussagen zu gleichwertiger Qualität; Confidence und Gelbanteil anhand realer Aufnahmen prüfen.

Lokale Personen- und Post-Erkennung für Home Assistant mit YOLOX-S/ONNX (Testversion), RTSP-Ringpuffer,
MQTT Discovery und optionaler Tür-/Garagentor-Kantenerkennung.

## Installation

Diese Software ist eine **Home-Assistant-App (Supervisor Add-on)**. Sie wird daher über den
Home Assistant **App Store** als benutzerdefiniertes App-Repository installiert:

1. **Einstellungen → Apps → App Store**
2. Menü **Repositories**
3. `https://github.com/smartify-your-home/smartify-person-detection#test/yolox-1.8.0-beta.1` hinzufügen (separate Test-App; stabile Version nicht entfernen)
4. **Smartify Person Detection** installieren

> HACS installiert keine Supervisor-Apps. Die Repository-Struktur ist deshalb für den
> Home-Assistant-App-Store aufgebaut; HACS ist für diesen App-Typ nicht der Installer.

## Wechsel von älteren „Postbote Detector“-Installationen

Der App-Slug wurde auf `smartify_person_detection` umbenannt. Home Assistant behandelt die App
deshalb als **neue App** und übernimmt den alten `/data`-Bereich nicht automatisch. Vor dem
Entfernen einer älteren Installation sollten insbesondere Tür-/Garagentor-Kalibrierungen und
weitere gewünschte Einstellungen gesichert bzw. in der neuen App neu gesetzt werden.

## Slideshow Persondetection

Beim Start der App wird die mitgelieferte Bildanzeige automatisch nach

`/homeassistant/www/slideshow_persondetection.html`

kopiert und ist in Home Assistant über

`/local/slideshow_persondetection.html`

erreichbar.

Die Slideshow übernimmt den unter `image_dir` konfigurierten Bildordner automatisch. Liegt
`image_dir` z. B. auf `/homeassistant/www/cam_pt2_motion`, verwendet die Slideshow automatisch
`/local/cam_pt2_motion/`. Auch die Anzahl der Ringpufferbilder wird aus `rtsp_max_files`
übernommen (maximal 100). Die Bilder werden nach `Last-Modified` sortiert und die Slideshow
verwendet einen neutralen mittelgrauen Hintergrund.

## Erkennungston

Die Sound-Konfiguration befindet sich auf der normalen **Konfiguration**-Seite der Home-Assistant-App,
also dort, wo auch RTSP, MQTT, Tür- und weitere App-Optionen eingestellt werden.

Die Sound-Optionen stehen dort zusammenhängend in dieser Reihenfolge:

- `sound_enabled` – Startzustand des globalen Sound-Schalters
- `sound_media_player` – gewünschte `media_player.*`-Entity
- `person_sound` – z. B. `/local/sounds/person.mp3`
- `post_sound` – z. B. `/local/sounds/post.mp3`
- `sound_time_window_enabled` – Zeitfenster aktivieren
- `sound_time_start` / `sound_time_end`
- `sound_media_content_type` – für MP3 standardmäßig `audio/mpeg`
- `sound_absolute_url` – standardmäßig **aus**; `/local/...` wird dann unverändert an Home Assistant übergeben
- `sound_base_url` – nur für absolute Sound-URLs optional

Für Browser-Mod-/Browser-Mediaplayer wird standardmäßig genau wie in einer Home-Assistant-Automation der relative Pfad `/local/...` verwendet. Nur wenn `sound_absolute_url` aktiviert ist, wird daraus eine absolute URL.

Ein Post-Treffer ist zugleich eine Person; pro Ereignis wird trotzdem nur **ein** Ton ausgegeben,
wobei der **Post-Ton Vorrang** hat. Zeitfenster über Mitternacht, z. B. `22:00` bis `07:00`,
werden unterstützt.

Die native Supervisor-App-Konfiguration kann keine dynamischen Vorschlagslisten aus den aktuell
vorhandenen Home-Assistant-Entities oder aus dem Dateisystem erzeugen. Deshalb werden Mediaplayer
und Sounddateien dort als Textfelder eingetragen. Die Beschreibungen enthalten passende Beispiele.

### Sounddatei-Auswahl direkt in der App

Die dynamische Dateiliste befindet sich auf der App-Seite **Sound testen** und nicht als zusätzliche Home-Assistant-Entity. Dort werden alle unterstützten Audiodateien unter `/homeassistant/www/` vorgeschlagen und bei der Auswahl automatisch als vollständiger `/local/...`-Pfad verwendet. Unterstützt werden MP3, WAV, OGG, M4A, AAC und FLAC.

Ist eine in der App-Konfiguration eingetragene lokale Sounddatei nicht vorhanden, erzeugt die App zusätzlich eine **persistente Home-Assistant-Warnmeldung** und schreibt den Fehler ins App-Protokoll. Wird nur ein Dateiname eingetragen und dieser ist im Soundordner eindeutig vorhanden, wird der korrekte `/local/...`-Pfad automatisch aufgelöst.

Die kurzzeitig in 1.6.10/1.6.11 angelegten MQTT-`select`-Entities für die Dateiauswahl werden ab 1.6.12 automatisch aus MQTT Discovery entfernt.

### Sound & Zeit – zweite Weboberfläche

Die ROI-/Kalibrieroberfläche bleibt ausschließlich für Bildbereiche sowie Tür-/Garagentor-Kalibrierung reserviert. Zusätzlich gibt es eine **zweite, getrennte Weboberfläche „Sound & Zeit“**.

Dort können ohne App-Neustart eingestellt und gespeichert werden:

- Mediaplayer
- Person- und Post-Sound aus allen gefundenen Dateien unter `/local/`
- Sound gesamt sowie Person/Post getrennt
- erlaubtes Zeitfenster
- Medientyp
- URL-Modus: relativer `/local/`-Pfad, **Extern-Automatik** oder manuelle Basis-URL

Die **Extern-Automatik** verwendet gezielt die in Home Assistant konfigurierte `external_url`. Die Seite zeigt `external_url` und `internal_url` an und bietet für Person/Post jeweils einen **URL-Test** und einen **Sound-Test**.

Der Sound-Test nutzt denselben `media_player.play_media`-Ablauf wie die automatische Erkennung; Sound-Schalter und Zeitfenster werden nicht umgangen. Die Einstellungen werden unter `/data/sound_settings.json` persistent gespeichert und überschreiben die Sound-Startwerte aus der normalen Add-on-Konfiguration.

### Sound-Schalter in Home Assistant

Über MQTT Discovery werden drei Schalter mit festen Standard-Entity-IDs angelegt:

- `switch.smartify_person_detection_sound` – Sound gesamt
- `switch.smartify_person_detection_person_sound` – Person-Ton
- `switch.smartify_person_detection_post_sound` – Post-Ton

Damit kann der gesamte Sound oder Person/Post getrennt stummgeschaltet werden. Die Schalterzustände
werden persistent gespeichert und können direkt in Dashboards, Szenen oder Automationen verwendet werden.

## Sprachansage über ein Home-Assistant-Script

Zusätzlich zum Erkennungston kann die App eine **Sprachansage** auslösen. Dazu wird ein
Home-Assistant-Script aufgerufen, das den Text in der Variable `message` erhält. Wie und wo
angesagt wird (Sonos, Echo, TTS-Engine, Lautstärke), legt allein dieses Script fest.

Einstellungen auf der Seite **Konfiguration**:

- `announce_script` – Script-Entity, z. B. `script.ansage`. Leer = keine Ansage (Standard).
- `post_announce_text` – Text bei einem Post-Treffer. Standard: `Die Post ist da`.
- `person_announce_text` – Text bei einer erkannten Person ohne Post-Treffer. Standard: leer.

Pro Erkennungsereignis wird höchstens **eine** Ansage ausgegeben, Post hat Vorrang vor Person.
Die Ansage ist unabhängig vom Erkennungston und dessen Schaltern. Ist das Sound-Zeitfenster
aktiviert, gilt es auch für die Ansage. Die App ruft `script.turn_on` mit
`variables: {message: "<Text>"}` auf; das Script muss ein Feld bzw. eine Variable `message`
auswerten.

## Automatische Resets

Automatische Timer-Resets für Person/Post sowie der Binary-Reset um Mitternacht sind
standardmäßig **deaktiviert**. Die Optionen können einzeln aktiviert werden.

## RTSP-Ringpuffer

Standardmäßig werden bis zu **100** Bilder als stabile Dateien
`rtsp_000.jpg` bis `rtsp_099.jpg` geführt. Die tatsächliche Frame-Zeit wird als Datei-mtime
gespeichert und erscheint damit als `Last-Modified`.

## Weboberfläche

Die normale Ingress-Hauptseite bleibt ausschließlich für Kamerabild, Personen-ROI, Haustür sowie optionale Garagentor-Kantenmessungen und deren Kalibrierung vorgesehen. Über den separaten Navigationsknopf **Sound & Zeit** wird eine zweite, getrennte Seite geöffnet. RTSP, MQTT und sonstige Basisoptionen bleiben auf der normalen Home-Assistant-Seite **Konfiguration**.

## Version

Aktuell: **1.7.0**

### 1.6.19 – Snapshot-Diagnose

Nach dem Kopieren eines Personen- oder Post-Snapshots protokolliert das Add-on Quell- und Zielpfad, Dateigröße, SHA256-Prüfsumme, Zeitstempel und Dateigleichheit. Beim Start werden außerdem die Container-Pfade und Schreibberechtigungen der Bildordner ausgegeben. Die bisherige Speicherung bleibt unverändert; die Diagnose soll abweichende Container-Mounts oder Quellbildprobleme sichtbar machen.


### Manuelle MQTT-Resets

Die App unterstützt drei Reset-Arten:

- `smartify_person_detection/person_reset` – nur Person auf OFF
- `smartify_person_detection/post_reset` – nur Post auf OFF
- `smartify_person_detection/reset` – Person und Post gemeinsam auf OFF

Wenn `person_auto_reset` bzw. `post_auto_reset` deaktiviert sind, bleiben erkannte Sensoren auf ON, bis ein manueller Reset erfolgt oder – falls `reset_binaries_at_midnight` aktiv ist – beim ersten Hauptschleifendurchlauf nach dem Datumswechsel auf OFF gesetzt wird.

### 1.6.20 – Snapshot-Speicherung

Person- und Post-Snapshots werden atomar geschrieben und anschließend auf identischen Inhalt geprüft. Der Dateizeitstempel entspricht der tatsächlichen Speicherung; MQTT-Snapshot-URLs folgen dem konfigurierten `snapshot_dir` und enthalten einen Cache-Busting-Parameter. Fehler werden ausdrücklich protokolliert.

### 1.6.21 – Supervisor-Mount-Schutz

Die App prüft vor jeder Dateianlage, ob `/homeassistant` vom Supervisor tatsächlich als Volume eingebunden und beschreibbar ist. Ist der Mount nicht vorhanden, wird die App mit eindeutiger Fehlermeldung beendet, statt Bilder irrtümlich im flüchtigen Container-Dateisystem zu speichern. Bei gültigem Mount erscheint die zugehörige `/proc/self/mountinfo`-Zeile im Protokoll.

### 1.6.22 – Pfadbereinigung

Führende und nachgestellte Leerzeichen in `image_dir` und `snapshot_dir` werden automatisch entfernt. Leere oder relative Pfade werden mit einer klaren Fehlermeldung abgewiesen, bevor Verzeichnisse angelegt werden. Dies verhindert, dass Snapshots bei einem versehentlich vorangestellten Leerzeichen in einem relativen Container-Ordner landen.


## Datei- und URL-Pfade (Stand 1.6.23)

Die Home-Assistant-App verwendet im Container den schreibbaren Mount `/homeassistant` für die HA-Konfiguration; in Home Assistant entspricht dies `/config`. Der URL-Pfad für Dateien unter `/homeassistant/www` lautet `/local`.

- **`image_dir`:** RTSP-Ringpuffer/Motion-Eingabebilder, z. B. `/homeassistant/www/pictures_person_detection`.
- **`snapshot_dir`:** Neueste Trefferbilder `person_latest.jpg` und `post_latest.jpg`, z. B. `/homeassistant/www/smartify_person_detection`.
- **`person_sound` / `post_sound`:** HA-Medien-IDs oder `/local/...`-Sound-URLs, **keine Linux-Snapshot-Pfade**.
- **`sound_base_url`:** Optionale HTTP(S)-Basisadresse für Soundwiedergabe, kein Speicherpfad.
- **`rtsp_url`:** Adresse des RTSP-Streams, kein Dateiverzeichnis.
- **`/data`:** Separater persistenter Speicher für Kalibrierung, Soundkonfiguration, ROI, Status und Entity-IDs; beim Neuinstallieren Daten sichern.
- **Slideshow:** `run.sh` erzeugt `/homeassistant/www/slideshow_persondetection.html` und die dazugehörige Konfigurations-JSON erst nach erfolgreicher Mount-Prüfung.

Die beiden frei konfigurierbaren **Linux-Verzeichnisse** sind somit `image_dir` und `snapshot_dir`. Ab 1.6.22 werden äußere Leerzeichen entfernt; leere oder relative Angaben werden abgewiesen. Bei einem ungültigen Mount bricht die Anwendung kontrolliert ab, statt in ein flüchtiges Verzeichnis zu schreiben.

**Release-Dokumentation:** Der Root-Changelog `CHANGELOG.md`, der für die App-Anzeige gespiegelte `smartify_person_detection/CHANGELOG.md` und `RELEASE_NOTES.md` halten Änderungen und Upgrade-Hinweise fest. Verbindliche Agent-Regeln: `AGENTS.md`.

## Post-Filter: Zustellzeit und Fahrzeug (ab 1.7.0)

Ein gelbes Oberteil allein reicht nicht immer (z. B. gelbe Daunenjacke am Sonntag). Zwei **optionale** Filter, beide standardmäßig aus. Greift ein Filter, wird der Treffer **nicht als Post**, sondern als **normale Person** gemeldet (Person-Sensor, Person-Ton/-Ansage; kein Post-Sensor, keine Post-Ansage).

**Zustellzeit**
- `post_schedule_enabled` – Filter aktivieren (Standard: aus)
- `post_days` – Zustelltage, kommagetrennt `mo,di,mi,do,fr,sa,so` (auch `mon..sun`). Standard: `mo,di,mi,do,fr,sa`
- `post_time_start` / `post_time_end` – Zustellfenster `HH:MM`. Standard: `07:00`–`17:00`
- `post_workday_entity` – optional, z. B. `binary_sensor.workday_sensor`. Ist er `off` (Feiertag), keine Post. Für Samstagszustellung im Workday-Sensor Samstag als Arbeitstag eintragen.

**Fahrzeug**
- `post_require_vehicle` – Filter aktivieren (Standard: aus)
- `post_vehicle_entities` – kommagetrennt, z. B. `binary_sensor.front_door_fahrzeug`
- `post_vehicle_window_seconds` – Fahrzeug muss aktuell `on` sein oder höchstens so viele Sekunden zuvor `off` geworden sein. Standard: `180`

Ist ein Sensor über die HA-API nicht abfragbar, wird der jeweilige Filter ignoriert (fail-open), damit keine echte Post verloren geht. Ein Sensor im Zustand `unavailable` zählt nicht als Fahrzeug. Im Protokoll erscheint bei einer Herabstufung `POST-FILTER: … nicht als Post gewertet (<Grund>)`.

## Version 1.6.24 – Folge-Trigger im RTSP-Modus

Löst ein Trigger-Sensor ein RTSP-Ereignis aus, ist die Erkennung gesperrt, bis alle Trigger `rtsp_rearm_off_seconds` lang OFF waren. Ab **1.6.24** darf ein **anderer** Trigger-Sensor, der in dieser Sperrphase erstmals ON ist, genau ein Folge-Ereignis auslösen (z. B. Fahrzeug-Sensor zuerst, Personen-Sensor einige Sekunden später). Derselbe Sensor löst pro Sperrphase weiterhin nur einmal aus; eine bereits gemeldete Person wird nicht doppelt gezählt, ein Post-Treffer hat Vorrang. Die Sprachansage (`announce_script`) wird nun auch im RTSP-Modus ausgelöst. Details: `CHANGELOG.md` und `RELEASE_NOTES.md`.

## Version 1.6.23 – Dokumentation und Release Notes

Version **1.6.23** synchronisiert die Dokumentation der Supervisor-App mit dem vorhandenen Code. **Keine Änderung** an YOLO, RTSP, MQTT, Sound und Snapshot-Schreiblogik. Aktuelle Änderungen, Upgrade-Hinweise und Einschränkungen stehen in [RELEASE_NOTES.md](https://github.com/smartify-your-home/smartify-person-detection/blob/main/RELEASE_NOTES.md) und in den identischen Root-/App-Changelogs. Die Entwicklungs- und Release-Vorgaben sind in [AGENTS.md](https://github.com/smartify-your-home/smartify-person-detection/blob/main/AGENTS.md) dokumentiert.

**Praxisprüfung:** Die Mount-Diagnose vom 11.11.2026 zeigt `device=2056` und `writable=True` für Bildquelle und Snapshot-Ziel. Das bestätigt die korrekte gemeinsame Dateisystem-Sicht im laufenden Add-on. Ein neues Trefferbild ist damit noch nicht automatisch nachgewiesen.

