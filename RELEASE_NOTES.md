# Smartify Person Detection – Release Notes

Die folgenden Hinweise beschreiben die Änderungen im Quellcode. Ein Eintrag hier **beweist nicht**, dass ein GitHub-Tag, GitHub-Release oder ein installiertes Supervisor-Image bereits existiert. Diese Zustände sind vor einer Veröffentlichung separat zu prüfen.

## v1.7.2 – Mediaplayer-Verfügbarkeit und korrekte Tonmeldung (2026-12-21)

**Behoben:** Wenn sich eine Browser-Mod-Entität ändert oder nicht verfügbar ist, kann HA die Serviceanfrage trotzdem annehmen. Die App überprüft nun das konkrete Mediaplayer-Ziel vor der Wiedergabe. Bei Fehlern gibt es eine persistente HA-Warnung, keinen falschen Erfolg und keinen Wechsel auf ein anderes Gerät.

**Neu:** Sound & Zeit kennzeichnet fehlende sowie nicht verfügbare Player. Eine erfolgreiche Serviceanfrage wird als Wiedergabeauftrag, nicht als Nachweis eines hörbaren Tons angezeigt. Bei einer erneuten erfolgreichen Prüfung wird die Warnung entfernt.

**Aktualisierung:** Über die Home-Assistant-App-Verwaltung aktualisieren, nach Freigabe und Veröffentlichung. Bestehende Sound-Einstellungen, Kalibrierung, MQTT-IDs, RTSP, Zähler und Snapshots bleiben erhalten. Bei Warnung den Mediaplayer unter Sound & Zeit korrigieren.

**Prüfstatus:** 6 neue Sound-Tests, Post- und RTSP-Regressionen, Python-Syntax, Shell-Syntax, YAML/JSON, Config-Schlüssel und Docker-COPY-Kontext bestanden. Alle vier Shutdown-Tests einschließlich PID-1 bestanden. Der Test verwendet bei fehlender Procfs-children-Datei die gleichwertige PPid-Auswertung; die SIGTERM-Prüfung bleibt erhalten. Kein vollständiger Docker-Build oder Ende-zu-Ende-Test der neuen Version auf HA.

**Veröffentlichungsstatus:** Vorbereitung; noch kein Release.

## v1.7.1 – App stoppt sauber (2026-12-11)

**Behoben:** Nach dem Stoppen zeigte Home Assistant die App als „Fehler“ an, und das Stoppen dauerte rund zehn Sekunden. Die App reagiert jetzt auf das Stoppsignal, beendet die Erkennung geordnet und meldet sich als **Gestoppt**.

**Unverändert:** Erkennung, Kalibrierung, Sound-Einstellungen, RTSP, MQTT, Snapshots und alle Optionen.

**Aktualisierung:** Home Assistant → Einstellungen → Apps → Smartify Person Detection aktualisieren (Image wird neu gebaut). Keine Konfigurationsänderung nötig.

**Prüfstatus:** `tests/test_supervise_shutdown.py` (inkl. PID 1 im eigenen PID-Namespace), `tests/test_post_filters.py` und `tests/test_rtsp_followup_trigger.py` bestanden; Shell- und Python-Syntax geprüft. Auf einer HAOS-18.4-Test-VM (amd64) gebaut, gestartet und gestoppt: Supervisor meldet **Gestoppt**. Erkennung mit echter Kamera nicht erneut geprüft.

**Veröffentlichungsstatus:** Versionsangabe im Repository ist kein GitHub-Tag/Release.

## v1.7.0 – Optionale Post-Filter gegen Fehlalarme (2026-11-22)

**Neu:** Zwei optionale Filter, damit gelb gekleidete Besucher nicht als Post gemeldet werden:
- **Zustellzeit:** nur an gewählten Tagen (Standard Mo–Sa) im Zeitfenster (Standard 07:00–17:00), optional nicht an Feiertagen über einen Arbeitstag-Sensor.
- **Fahrzeug:** nur wenn kurz davor (Standard 180 s) ein Fahrzeug-Sensor ausgelöst hat.

Greift ein Filter, wird die Person trotzdem als **Person** gemeldet – nur die Post-Meldung entfällt.

**Unverändert:** Ohne Aktivierung verhält sich die App wie 1.6.24.

**Aktualisierung:** Home Assistant → Einstellungen → Apps → App Store → Smartify Person Detection aktualisieren, danach in der Konfiguration `post_schedule_enabled` und/oder `post_require_vehicle` aktivieren und die App neu starten.

**Prüfstatus:** `tests/test_post_filters.py` (inkl. Praxisfall Sonntag 11:12) und `tests/test_rtsp_followup_trigger.py` bestanden; Python kompiliert, YAML/Schema geprüft. **Nicht** in einer laufenden HA-Instanz Ende-zu-Ende geprüft.

**Veröffentlichungsstatus:** Versionsangabe im Repository ist kein GitHub-Tag/Release.

## v1.6.24 – Post wird auch erkannt, wenn zuerst das Fahrzeug auslöst (2026-11-12)

**Behoben:** Fährt das Postauto vor, löst meist zuerst der Fahrzeug-Sensor aus. Bisher war die Erkennung danach gesperrt, bis alle Trigger 10 s OFF waren – der Zusteller, der erst einige Sekunden später ausstieg, wurde nie ausgewertet. Jetzt löst ein anderer Trigger-Sensor, der während der Sperre erstmals ON ist, ein Folge-Ereignis aus.

**Behoben:** Die Sprachansage über `announce_script` funktionierte nur im Ordner-Modus. Sie wird nun auch im RTSP-Modus ausgelöst.

**Unverändert:** Flatterschutz je Sensor, Wieder-Scharfschaltung, Post vor Person, keine doppelte Personenmeldung innerhalb einer Sperrphase, YOLO-/Gelb-Schwellen, MQTT, Snapshots, Kalibrierung.

**Aktualisierung:** Home Assistant → Einstellungen → Apps → App Store → Smartify Person Detection aktualisieren (Image wird neu gebaut). Keine Konfigurationsänderung nötig. Wer `announce_script` gesetzt hat **und** eine eigene Ansage-Automation betreibt, sollte eine von beiden deaktivieren, sonst wird doppelt angesagt.

**Prüfstatus:** Regressionstest `tests/test_rtsp_followup_trigger.py` bestanden (Ablauf vom 12.11.2026 nachgestellt, schlägt mit 1.6.23 fehl). Die Erkennungsfunktion `analyze()` wurde zusätzlich mit einem verkleinerten Bildschirmfoto des Ereignisses (motion_049) geprüft: Person und Post erkannt. **Nicht** in einer laufenden HA-Instanz Ende-zu-Ende geprüft.

**Veröffentlichungsstatus:** Versionsangaben im Repository sind nicht gleichbedeutend mit einem GitHub-Tag oder GitHub-Release; beides existiert für dieses Repository bisher nicht.

## v1.6.23 – Dokumentation und Release-Angaben (2026-11-11)

**Neu:** Alle Nutzer- und Entwicklerdokumente sind auf den Stand 1.6.23 abgestimmt. Root- und App-Changelog enthalten den gleichen Versionsverlauf; für neue Versionen gelten verbindliche Release- und Testregeln aus `AGENTS.md`.

**Nachgewiesen:** Das Laufzeitprotokoll vom 11.11.2026 um 21:02:53 zeigt für `/homeassistant/www/pictures_person_detection` und `/homeassistant/www/smartify_person_detection` jeweils `device=2056`, `writable=True`. Damit ist die Mount-Sicht im laufenden Add-on konsistent mit dem HA-Dateisystem. Die Aktualisierung der JPG-Dateien nach einem neuen Treffer wurde für diese Version nicht unabhängig verifiziert.

**Unverändert:** YOLO-Erkennung, RTSP-Trigger, MQTT, Sound, Kalibrierung und Snapshot-Schreiblogik wurden für 1.6.23 nicht funktional angepasst.

**Aktualisierung:** Home Assistant → Einstellungen → Apps → App Store → Smartify Person Detection aktualisieren. Bei Änderungen der Container-Einbindung kann ein Neuaufbau sinnvoll sein. **Keine Deinstallation ohne Sicherung** der Add-on-Daten und Kalibrierungen unter `/data`.

**Bekannte Einschränkung:** Ein erfolgreiches Schreiben innerhalb des Add-ons belegt allein noch nicht, dass ein anderes Dateisystem dieselbe Datei sieht. Bei Bedarf Snapshot-Mount-Log und tatsächliches Dateidatum nach einem neuen Trigger prüfen.

**Veröffentlichungsstatus:** Versionsangaben und Release Notes im Repository sind nicht gleichbedeutend mit einem bereits erzeugten GitHub-Tag oder GitHub-Release.

## v1.6.22 – Pfadeingaben gegen versehentliche Leerzeichen absichern

**Behoben:** Führende/nachgestellte Leerzeichen in `image_dir` und `snapshot_dir` werden entfernt. Leere und relative Verzeichnisangaben werden mit klarer Fehlermeldung abgewiesen.

**Auswirkung:** Ein Eintrag wie ` snapshot_dir: " /homeassistant/www/smartify_person_detection"` führte bisher zu einem relativen Pfad im Container, obwohl die Ausgabe optisch wie ein HA-Pfad aussah.

**Update:** Supervisor-App über den Home-Assistant-App-Store aktualisieren/bei Bedarf neu aufbauen. Nach dem Start die Mount-Meldung prüfen. Ein zuvor in das Container-Overlay geschriebenes Bild wird nicht automatisch übernommen; der nächste echte Trigger erstellt einen neuen Snapshot.

**Prüfstatus:** Quellcodeänderung vorhanden; vollständige Ende-zu-Ende-Validierung in einer frisch gestarteten HA-App nur durch Laufzeitprotokoll und Sichtprüfung nachweisbar.

## v1.6.21 – Home-Assistant-Mountschutz

**Behoben:** Vor `mkdir -p /homeassistant/www` und der Installation der Slideshow kontrolliert `run.sh`, ob `/homeassistant` tatsächlich gemountet und beschreibbar ist. Fehlender Mount beendet die App mit einer klaren Meldung.

**Wichtig:** `homeassistant_config` gehört unter `/homeassistant`; `/data` sind Add-on-eigene Daten. Das Mapping ist in `config.yaml` mit `read_only: false` konfiguriert. Ein Restart allein repariert keine unpassende installierte Containerkonfiguration garantiert.

## v1.6.20 – Sichere Personen- und Post-Snapshots

**Behoben:** `person_latest.jpg` und `post_latest.jpg` werden erst vollständig in eine temporäre Datei geschrieben und dann atomar ersetzt. Die Anwendung liest die Datei zurück, vergleicht den Inhalt und protokolliert den aktuellen Speicherzeitpunkt. MQTT-Snapshot-Attribute verwenden den konfigurierten Ordner statt fester URLs.

**Kompatibilität:** Die beiden stabilen JPG-Dateinamen bleiben erhalten. RTSP-Ringpuffer und Erkennung bleiben unverändert.

**Historischer Hinweis:** Im bestehenden Changelog wird unter derselben Versionsnummer 1.6.20 auch eine Sprachansage-Funktion beschrieben. Die historische Zuordnung ist nicht abschließend geklärt; vor Veröffentlichung eines Tags ist die Git-Historie zu prüfen.

## v1.6.19 – Snapshot-Diagnose

**Neu:** Quell- und Zieldateien werden im Log mit Größe, Zeitstempel, Prüfsumme und Dateisysteminformationen verglichen. Die Diagnose allein repariert keinen Mount.

## Typische Pfade

| Konfiguration | Zweck | Beispiel |
| --- | --- | --- |
| `image_dir` | RTSP-/Motion-Bilder, rotierender Frame-Puffer | `/homeassistant/www/pictures_person_detection` |
| `snapshot_dir` | Letzte erfolgreich erkannte Person/Post | `/homeassistant/www/smartify_person_detection` |
| `person_sound`, `post_sound` | HA-Medienreferenz, kein Linux-Zielordner | `/local/sounds/besuch.mp3` |
| `sound_base_url` | Optionale HTTPS-Basisadresse | Nur bei manuellem URL-Modus |

**Pfadprinzip:** `/homeassistant/www/<ordner>` im App-Container entspricht `/config/www/<ordner>` in Home Assistant und wird per `/local/<ordner>/` ausgeliefert, **wenn** der Home-Assistant-Mount korrekt besteht.

## Für künftige Versionen

Neue und geänderte Funktionen brauchen gleichzeitig aktualisierte `AGENTS.md`-Regeln (falls erforderlich), Root-/App-Changelog, README/DOCS, diese Release Notes, konsistente Versionsmetadaten und aussagekräftige GitHub-Release-Notizen. Ein GitHub-Release darf erst nach tatsächlicher Veröffentlichung als vorhanden gemeldet werden.
