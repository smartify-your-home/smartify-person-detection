# Smartify Person Detection – Dokumentation

Smartify Person Detection ist eine lokale Home-Assistant-App für Personen- und Post-Erkennung mit YOLO11/ONNX, RTSP-Ringpuffer, MQTT Discovery sowie optionaler Tür-/Garagentor-Kantenerkennung.

## Konfiguration

Die normale Home-Assistant-App-Seite **Konfiguration** ist die zentrale Stelle für MQTT, Erkennung, Reset-Verhalten, Sound, RTSP sowie Tür-/Garagentor-Optionen.

Die Ingress-Weboberfläche **Bildbereiche & Kalibrierung** ist ausschließlich für Kamerabild, Personen-ROI und die Kalibrierung der Tür-/Garagentor-Kanten vorgesehen.

## Sound

Die Sound-Konfiguration erfolgt auf der normalen App-Konfigurationsseite. Dort stehen die Sound-Optionen zusammenhängend:

- `sound_enabled`
- `sound_media_player`
- `person_sound`
- `post_sound`
- `sound_time_window_enabled`
- `sound_time_start`
- `sound_time_end`
- `sound_media_content_type`
- `sound_base_url`

Sounddateien unter `/homeassistant/www/` sind über `/local/...` erreichbar.

Die App veröffentlicht drei MQTT-Switches:

- `switch.smartify_person_detection_sound`
- `switch.smartify_person_detection_person_sound`
- `switch.smartify_person_detection_post_sound`

Damit kann Sound global sowie für Person und Post getrennt stummgeschaltet werden.

## Slideshow

Die Slideshow wird nach `/homeassistant/www/slideshow_persondetection.html` installiert und ist unter `/local/slideshow_persondetection.html` erreichbar. Der Bildpfad folgt automatisch dem konfigurierten `image_dir`.

## Changelog

Der vollständige Changelog befindet sich direkt bei der App unter **Changelog** sowie im Repository.


## Sound-URL-Auflösung

Für Sounddateien unter `/local/...` gilt ab 1.6.9:

- `sound_absolute_url: false` (Standard): der relative Pfad `/local/...` wird unverändert an `media_player.play_media` übergeben. Das entspricht dem Verhalten einer normalen Home-Assistant-Automation und ist besonders für Browser Mod geeignet.
- `sound_absolute_url: true`: die App erzeugt eine absolute URL. Priorität: manuelle `sound_base_url`, danach `external_url`, danach `internal_url`.

Für MP3 ist `sound_media_content_type` standardmäßig `audio/mpeg`.


## Dynamische Sounddatei-Auswahl

Die dynamische Sounddatei-Auswahl befindet sich auf der eigenen App-Seite **Sound testen**. Dort wird die Liste beim Öffnen aus `/homeassistant/www/` aufgebaut. Eine Auswahl setzt intern automatisch den passenden `/local/...`-Pfad.

Wenn eine lokal konfigurierte Sounddatei fehlt, wird eine persistente Home-Assistant-Benachrichtigung erzeugt. Ein allein eingetragener Dateiname wird automatisch auf einen eindeutigen Treffer im Soundordner aufgelöst.

Die in 1.6.10/1.6.11 verwendeten MQTT-`select`-Entities für Person/Post werden ab 1.6.12 per leerem retained Discovery-Payload entfernt.


## Sound & Zeit – zweite Weboberfläche

Die ROI-/Kalibrieroberfläche enthält weiterhin keine Sound-Einstellungen. Über **Sound & Zeit** wird eine zweite, getrennte Seite geöffnet.

Diese Seite lädt vorhandene `media_player.*`-Entities aus Home Assistant und scannt rekursiv `/homeassistant/www/` nach MP3, WAV, OGG, M4A, AAC und FLAC. Die gefundenen Dateien werden als `/local/...` angeboten.

Einstellungen werden sofort in `/data/sound_settings.json` gespeichert und gelten ohne App-Neustart. Sie überschreiben die Sound-Startwerte aus der normalen Add-on-Konfiguration.

URL-Modi:

- **Relativer /local/-Pfad** – entspricht einer klassischen HA-Automation.
- **Extern-Automatik** – verwendet ausschließlich die Home-Assistant-`external_url`.
- **Manuelle Basis-URL** – verwendet eine explizit eingetragene HTTP/HTTPS-Basis-URL.

Für Person und Post stehen jeweils zwei Tests bereit:

1. **URL testen** prüft die tatsächlich aufgelöste URL serverseitig und öffnet eine absolute URL zusätzlich im Browser.
2. **Ton testen** verwendet denselben Codepfad wie die automatische Erkennung inklusive Sound-Freigaben, Zeitfenster, Dateiauflösung und `media_player.play_media`.

Fehlt bei Extern-Automatik die `external_url`, wird dies ausdrücklich als Fehler gemeldet.

**Mediaplayer-Prüfung (ab 1.7.2):** Beim Start und Speichern der Sound-Einstellungen (wenn Sound für mindestens eine konfigurierte Datei aktiv ist) sowie vor jeder erlaubten Tonwiedergabe wird das Ziel geprüft. Fehlt die Entität, ist sie unbekannt/nicht verfügbar oder lässt sie sich nicht abfragen, erscheint eine persistente Home-Assistant-Warnmeldung (sofern die HA-API erreichbar ist). Ein erneuter erfolgreicher Test oder eine Konfigurationsprüfung mit deaktiviertem Sound entfernt die Warnung. In Sound & Zeit ist der problematische Player gekennzeichnet. Bitte dann eine erreichbare Entity auswählen; ein neuer Player wird nicht automatisch gewählt. Ein akzeptierter Wiedergabeauftrag garantiert noch keine hörbare Audioausgabe.

## Fehlerbehebung 1.6.13

Ein Einrückungsfehler im neuen Sound-Auswahl-Endpunkt aus 1.6.12 wurde behoben. Die App startet damit wieder korrekt; die Sound-Testseite bleibt unverändert verfügbar.


## Änderung 1.6.14

Beim Öffnen der App-Weboberfläche wird die Seite **Sound testen** direkt angezeigt. Sie scannt jetzt den gesamten Home-Assistant-`/local/`-Bereich, also rekursiv `/homeassistant/www/`, nach MP3, WAV, OGG, M4A, AAC und FLAC. Dadurch erscheinen auch Audiodateien außerhalb von `/local/sounds/` automatisch in der Auswahlliste. Die Testknöpfe befinden sich direkt neben der Person- bzw. Post-Auswahl; **Bildbereiche & Kalibrierung** bleibt über einen separaten Link erreichbar.


## Änderung 1.6.15

Die Sound-Testseite wurde aus Ingress entfernt. Die Weboberfläche ist wieder ausschließlich für ROI, Bildbereiche sowie Tür-/Garagentor-Kalibrierung vorgesehen.


## Änderung 1.6.16

Eine zweite Weboberfläche **Sound & Zeit** wurde ergänzt. Die ROI-/Kalibrierseite bleibt inhaltlich getrennt. Die Soundseite speichert Einstellungen persistent, bietet dynamische Mediaplayer- und Audio-Dateilisten, Extern-Automatik über Home Assistants `external_url`, URL-Tests sowie End-to-End-Soundtests.


## MQTT-Reset-Verhalten

Unterstützte Topics:

- `<prefix>/person_reset` – nur Person
- `<prefix>/post_reset` – nur Post
- `<prefix>/reset` – Person und Post gemeinsam

Payload jeweils: `RESET`.

Auto-Reset:

- `person_auto_reset: true` → Person wird nach `person_sensor_on_seconds` zurückgesetzt.
- `post_auto_reset: true` → Post wird nach `binary_sensor_on_seconds` zurückgesetzt.
- Ist der jeweilige Auto-Reset deaktiviert, bleibt der Sensor auf ON, bis ein manueller Reset oder ein Mitternachtsreset erfolgt.
- `reset_binaries_at_midnight: true` setzt Person und Post beim ersten Hauptschleifendurchlauf nach dem lokalen Datumswechsel auf OFF; gleichzeitig werden die Tageszähler zurückgesetzt.


## Änderung 1.6.20

Optionale Sprachansage über ein Home-Assistant-Script: `announce_script` (z. B. `script.ansage`), `post_announce_text` (Standard „Die Post ist da“) und `person_announce_text`. Das Script wird per `script.turn_on` mit der Variable `message` aufgerufen. Pro Ereignis höchstens eine Ansage, Post hat Vorrang; ein aktiviertes Sound-Zeitfenster gilt auch für die Ansage. Leeres Script oder leerer Text = keine Ansage.

## Änderung 1.6.18

Die Reset-Topics wurden auf genau drei Varianten bereinigt: `person_reset`, `post_reset` und `reset`. Der vorübergehende Legacy-Alias `person/reset` wurde wieder entfernt.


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

