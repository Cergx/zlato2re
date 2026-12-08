import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from automation.host_paths import (
    CONFIG_ENV,
    HostConfigError,
    assert_writable_target,
    resolve_host_path,
)


class HostPathTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1])
        self.root = Path(self.temp.name)
        self.inputs = self.root / "inputs"
        self.inputs.mkdir()
        self.config_path = self.root / "host.json"
        self.config = {
            "project_root": str(Path(__file__).resolve().parents[1]),
            "authoritative_zlato2": str(self.inputs / "zlato2"),
            "authoritative_dxwnd": str(self.inputs / "dxwnd"),
            "legacy_zlato2": str(self.inputs / "legacy"),
            "ghidra_home": str(self.inputs / "ghidra"),
        }
        for key in self.config:
            if key != "project_root":
                Path(self.config[key]).mkdir()
        self._write_config()

    def tearDown(self):
        self.temp.cleanup()

    def _write_config(self):
        self.config_path.write_text(json.dumps(self.config), encoding="utf-8")

    def test_config_and_environment_path_resolution(self):
        with patch.dict(os.environ, {CONFIG_ENV: str(self.config_path)}):
            self.assertEqual(resolve_host_path("authoritative_zlato2"), Path(self.config["authoritative_zlato2"]).resolve())
            with self.assertRaisesRegex(HostConfigError, "Unknown host path key"):
                resolve_host_path("authoritative_zlato22")
            alternate = self.root / "alternate"
            alternate.mkdir()
            with patch.dict(os.environ, {"ZLATO2RE_AUTHORITATIVE_ZLATO2": str(alternate)}):
                self.assertEqual(resolve_host_path("authoritative_zlato2"), alternate.resolve())
                self.assertEqual(assert_writable_target(self.root / "output"), (self.root / "output").resolve())
                with self.assertRaisesRegex(HostConfigError, "immutable input"):
                    assert_writable_target(alternate / "generated")
                with self.assertRaisesRegex(HostConfigError, "overlaps immutable input"):
                    assert_writable_target(self.root)

    def test_rejects_host_config_for_another_checkout(self):
        self.config["project_root"] = str(self.root)
        self._write_config()
        with patch.dict(os.environ, {CONFIG_ENV: str(self.config_path)}):
            with self.assertRaisesRegex(HostConfigError, "but this checkout is"):
                resolve_host_path("authoritative_zlato2")


if __name__ == "__main__":
    unittest.main()
