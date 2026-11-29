"""Tests for the template tooling and the import-safe add-on modules."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

import anki_stubs

manager = anki_stubs.install()

import bump  # noqa: E402
import make_ankiaddon as packaging  # noqa: E402
import scaffold  # noqa: E402
from addon import config as addon_config  # noqa: E402
from addon import update_welcome  # noqa: E402


class TestBump(unittest.TestCase):
    def test_increment_rules(self):
        self.assertEqual(bump.increment_version("1.2.3", "patch"), "1.2.4")
        self.assertEqual(bump.increment_version("1.2.3", "minor"), "1.3")
        self.assertEqual(bump.increment_version("1.2.3", "major"), "2.0")
        self.assertEqual(bump.increment_version("1.2", "patch"), "1.2.1")
        self.assertEqual(bump.increment_version("1.2.3", "3.0.0"), "3.0.0")

    def test_sync_and_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text(
                json.dumps({"name": "X", "package": "x", "version": "0.1.0", "human_version": "0.1.0"}),
                encoding="utf-8",
            )
            bump.sync_version("2.1.0", root)
            self.assertEqual((root / "VERSION").read_text(encoding="utf-8").strip(), "2.1.0")
            manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["version"], "2.1.0")
            self.assertEqual(manifest["human_version"], "2.1.0")
            self.assertEqual(bump.read_current_version(root), "2.1.0")

    def test_invalid_version_rejected(self):
        with self.assertRaises(ValueError):
            bump.validate_version("v1.2")


class TestPackaging(unittest.TestCase):
    def test_artifact_names(self):
        zip_name, final = packaging.artifact_names(
            "my_addon", "1.0.0", datetime(2026, 1, 2, 3, 4)
        )
        self.assertEqual(zip_name, "my_addon_v1.0.0_202601020304.zip")
        self.assertEqual(final, "my_addon_v1.0.0_202601020304.ankiaddon")

    def test_gitignore_filtering(self):
        root = Path("/project")
        patterns = ["__pycache__/", "addon/meta.json"]
        self.assertTrue(packaging.is_ignored(root / "addon" / "meta.json", root, patterns))
        self.assertFalse(packaging.is_ignored(root / "addon" / "config.json", root, patterns))


class TestConfig(unittest.TestCase):
    def setUp(self):
        manager.config = {}
        addon_config.refresh_settings()

    def test_defaults(self):
        settings = addon_config.get_settings()
        self.assertTrue(settings.enabled)
        self.assertEqual(settings.greeting, "Hello from My Addon")
        self.assertEqual(settings.max_items, 5)

    def test_coercion_and_clamping(self):
        manager.config = {"enabled": "no", "greeting": 123, "max_items": 999}
        settings = addon_config.refresh_settings()
        self.assertFalse(settings.enabled)
        self.assertEqual(settings.greeting, "Hello from My Addon")
        self.assertEqual(settings.max_items, 50)

    def test_ensure_defaults_fills_missing_keys(self):
        manager.config = {"greeting": "Hi"}
        cfg = addon_config.ensure_defaults()
        self.assertEqual(cfg["greeting"], "Hi")
        self.assertTrue(cfg["enabled"])
        self.assertEqual(cfg["max_items"], 5)


class TestUpdateWelcome(unittest.TestCase):
    def setUp(self):
        manager.meta = {}

    def test_shown_once_per_version(self):
        self.assertTrue(update_welcome.should_show_welcome())
        update_welcome.mark_welcome_seen()
        self.assertFalse(update_welcome.should_show_welcome())
        self.assertEqual(
            manager.meta["last_seen_version"], update_welcome._current_version()
        )

    def test_supporter_opt_out(self):
        manager.meta = {"supporter_opt_out": True}
        self.assertFalse(update_welcome.should_show_welcome())


class TestScaffold(unittest.TestCase):
    def test_mapping_contains_all_placeholders(self):
        mapping = scaffold.build_mapping("Cool Cards", "cool_cards", "999", "0.2.0")
        self.assertEqual(mapping["My Addon"], "Cool Cards")
        self.assertEqual(mapping["my_addon"], "cool_cards")
        self.assertEqual(mapping["1234567890"], "999")
        self.assertEqual(mapping["0.1.0"], "0.2.0")

    def test_generated_project_is_replaced(self):
        mapping = scaffold.build_mapping("Cool Cards", "cool_cards", "999", "0.2.0")
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "cool-cards"
            self.assertEqual(scaffold.scaffold(dest, mapping), 0)
            manifest = json.loads((dest / "addon" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["name"], "Cool Cards")
            self.assertEqual(manifest["package"], "cool_cards")
            self.assertEqual(manifest["version"], "0.2.0")
            self.assertIn("Cool Cards", (dest / "README.md").read_text(encoding="utf-8"))
            self.assertTrue((dest / "addon" / "Support" / "README.md").exists())
            self.assertFalse((dest / "addon" / "Support" / "UPI.jpg").exists())
            self.assertFalse((dest / "scaffold.py").exists())

    def test_template_itself_unchanged(self):
        manifest = json.loads((scaffold.TEMPLATE_ROOT / "addon" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "My Addon")
        self.assertEqual(manifest["package"], "my_addon")


if __name__ == "__main__":
    unittest.main()
