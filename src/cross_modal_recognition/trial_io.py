import json
from dataclasses import dataclass
from pathlib import Path

from mxbiflow.core.path import get_internal_state_path

from .constants import CURSOR_FILENAME


@dataclass(frozen=True)
class TrialCursor:
    bundle_root: Path
    subject_id: str

    @property
    def _path(self) -> Path:
        return (
            get_internal_state_path()
            / "cross_modal_recognition"
            / CURSOR_FILENAME
        )

    @property
    def _bundle_key(self) -> str:
        return str(self.bundle_root.resolve())

    def next_index(self, trial_count: int) -> int:
        if trial_count <= 0:
            raise ValueError("trial_count must be > 0")

        state = self._load()
        bundle_state = state.get(self._bundle_key, {})
        index = int(bundle_state.get(self.subject_id, 0))
        return index % trial_count

    def advance(self, last_index: int) -> None:
        state = self._load()
        bundle_state = state.setdefault(self._bundle_key, {})
        bundle_state[self.subject_id] = last_index + 1
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(state, indent=2), encoding="utf-8")

    def _load(self) -> dict[str, dict[str, int]]:
        if not self._path.exists():
            return {}
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        if not isinstance(raw, dict):
            return {}
        state: dict[str, dict[str, int]] = {}
        for bundle_root, bundle_state in raw.items():
            if not isinstance(bundle_state, dict):
                continue
            state[str(bundle_root)] = {
                str(subject_id): int(index)
                for subject_id, index in bundle_state.items()
            }
        return state
