import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mxbiflow.core import ConfigStore

from cross_modal_recognition.config import (
    CrossModalRecognitionConfig,
    get_cross_modal_config_path,
)


class ConfigTest(unittest.TestCase):
    def test_config_path_uses_repo_base_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base_path = Path(tmp)
            with patch(
                "cross_modal_recognition.config.get_base_path",
                return_value=base_path,
            ):
                self.assertEqual(
                    get_cross_modal_config_path(),
                    base_path / "config" / "cross_modal_recognition.json",
                )

    def test_config_store_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base_path = Path(tmp)
            config_path = base_path / "config" / "cross_modal_recognition.json"
            store = ConfigStore(config_path, CrossModalRecognitionConfig)
            updated = store.value.model_copy(update={"bundle_dir": "/tmp/bundle"})
            store.save(updated)

            reloaded = ConfigStore(config_path, CrossModalRecognitionConfig).value
            self.assertEqual(reloaded.bundle_dir, "/tmp/bundle")


if __name__ == "__main__":
    unittest.main()
