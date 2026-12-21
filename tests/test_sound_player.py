"""Regressionstest für fehlende bzw. nicht verfügbare Sound-Zielentitäten.

Keine Kamera, kein MQTT, kein HA erforderlich; die HA-API wird simuliert.
"""
import ast
import re
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote

APP = Path(__file__).resolve().parents[1] / "smartify_person_detection" / "app.py"
NAMES = {"_ha_entity_state", "_sound_player_problem", "_validate_sound_player", "play_detection_sound", "validate_configured_sounds"}
nodes = [node for node in ast.parse(APP.read_text(encoding="utf-8")).body
         if isinstance(node, ast.FunctionDef) and node.name in NAMES]
assert {node.name for node in nodes} == NAMES
PLAYER = "media_player.test"
NOTICE = "smartify_person_detection_sound_player_unavailable"


class SoundPlayerTests(unittest.TestCase):
    def setUp(self):
        self.state = {"state": "idle"}
        self.calls = []
        self.ns = {
            "re": re, "quote": quote,
            "_ha_api_request": self.api,
            "sound_settings_lock": threading.Lock(),
            "sound_switch_lock": threading.Lock(),
            "sound_settings": {"media_player": PLAYER, "person_sound": "/local/person.mp3",
                               "post_sound": "/local/post.mp3", "media_content_type": "audio/mpeg"},
            "sound_switches": {"master": True, "person": True, "post": True},
            "sound_time_allowed": lambda **kwargs: True,
            "_effective_sound_choice": lambda kind: "/local/" + kind + ".mp3",
            "_resolve_sound_content_id": lambda value, **kwargs: value,
            "_scan_sound_files": lambda: ["/local/person.mp3", "/local/post.mp3"],
            "_normalize_sound_choice": lambda value, **kw: value,
            "_dismiss_sound_problem": lambda kind: None,
            "print": lambda *args: None,
        }
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(APP), "exec"), self.ns)

    def api(self, path, payload=None, timeout=10):
        self.calls.append((path, payload))
        if path == "/states/" + PLAYER:
            if isinstance(self.state, Exception):
                raise self.state
            return self.state
        return []

    def plays(self):
        return [payload for path, payload in self.calls if path == "/services/media_player/play_media"]

    def notice(self, action):
        return [payload["notification_id"] for path, payload in self.calls
                if path == "/services/persistent_notification/" + action]

    def test_missing_entity_http_404(self):
        self.state = HTTPError("http://test", 404, "Not Found", None, None)
        self.assertFalse(self.ns["play_detection_sound"]("person"))
        self.assertFalse(self.plays())
        self.assertEqual(self.notice("create"), [NOTICE])

    def test_unavailable_unknown_and_api_failure(self):
        for state in ({"state": "unavailable"}, {"state": "unknown"}, {}, None, TimeoutError()):
            with self.subTest(state=state):
                self.calls.clear()
                self.state = state
                self.assertFalse(self.ns["play_detection_sound"]("post"))
                self.assertFalse(self.plays())
                self.assertEqual(self.notice("create"), [NOTICE])

    def test_available_player_clears_warning_and_requests_sound(self):
        for state in ("idle", "playing", "off"):
            with self.subTest(state=state):
                self.calls.clear()
                self.state = {"state": state}
                self.assertTrue(self.ns["play_detection_sound"]("person"))
                self.assertEqual(self.notice("dismiss"), [NOTICE])
                self.assertEqual(self.plays(), [{"entity_id": PLAYER,
                    "media_content_id": "/local/person.mp3", "media_content_type": "audio/mpeg"}])

    def test_disabled_sound_and_time_window_preserved(self):
        self.ns["sound_switches"]["master"] = False
        self.assertFalse(self.ns["play_detection_sound"]("person"))
        self.assertEqual(self.calls, [])
        self.ns["sound_switches"]["master"] = True
        self.ns["sound_time_allowed"] = lambda **kwargs: False
        self.assertFalse(self.ns["play_detection_sound"]("person"))
        self.assertEqual(self.calls, [])

    def test_config_validation_warns_and_clears(self):
        self.state = {"state": "unavailable"}
        self.ns["validate_configured_sounds"]()
        self.assertEqual(self.notice("create"), [NOTICE])
        self.assertFalse(self.plays())
        self.ns["sound_switches"]["master"] = False
        self.calls.clear()
        self.ns["validate_configured_sounds"]()
        self.assertEqual(self.notice("dismiss"), [NOTICE])
        self.assertFalse(self.notice("create"))

    def test_bad_entity_id(self):
        self.ns["sound_settings"]["media_player"] = ""
        self.assertFalse(self.ns["play_detection_sound"]("person"))
        self.assertFalse(self.plays())
        self.assertEqual(self.notice("create"), [NOTICE])


if __name__ == "__main__":
    unittest.main()
