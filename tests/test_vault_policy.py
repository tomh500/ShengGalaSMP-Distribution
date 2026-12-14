"""Offline checks only. No real service or database is accessed."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
with patch.dict(sys.modules, {"fcntl": Mock()}):
    import topologyctl


class VaultPolicy(unittest.TestCase):
    def load_node(self, stop="stop", required=True, **java):
        node = {"unit": "game.service", "java": {"stop": stop, **java}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "topology.json"
            path.write_text(json.dumps({"nodes": {"game": node}, "require_master_vault": required}))
            return topologyctl.load(path)

    def test_required_only_for_games(self):
        with self.assertRaises(ValueError):
            self.load_node()
        self.assertIn("game", self.load_node(stop="end"))
        self.assertIn("game", self.load_node(required=False))

    def test_both_digests_and_absolute_path_required(self):
        valid = dict(preflight=str(Path(__file__).resolve()), vault_sha256="a"*64, adapter_sha256="b"*64)
        self.assertIn("game", self.load_node(vault=valid))
        for invalid in (dict(preflight="relative"), dict(adapter_sha256="x"*64), dict(vault_sha256=None)):
            with self.assertRaises(ValueError):
                self.load_node(vault={**valid, **invalid})


if __name__ == "__main__":
    unittest.main()
