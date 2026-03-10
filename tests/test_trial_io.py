import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cross_modal_recognition.trial_io import TrialCursor


class TrialCursorTest(unittest.TestCase):
    def test_cursor_advances_and_wraps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            cursor = TrialCursor(base / "bundle", "test")

            with patch(
                "cross_modal_recognition.trial_io.get_internal_state_path",
                return_value=base / ".mxbiflow" / "state",
            ):
                self.assertEqual(cursor.next_index(3), 0)
                cursor.advance(0)
                self.assertEqual(cursor.next_index(3), 1)
                cursor.advance(2)
                self.assertEqual(cursor.next_index(3), 0)


if __name__ == "__main__":
    unittest.main()
