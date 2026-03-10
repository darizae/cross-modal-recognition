from pathlib import Path

from mxbiflow import set_base_path
from mxbiflow.bootstrap import init_gameloop
from mxbiflow.core import ConfigStore
from mxbiflow.core.path import get_config_session_path, get_mxbi_config_path
from mxbiflow.models.animal import AnimalConfig
from mxbiflow.models.session import SessionConfig
from mxbiflow.scene import SceneManager
from pymxbi import MXBIModel
from pymxbi.detector import MockDetectorModel
from pymxbi.rewarder import MockRewarderModel
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from .bundle_dir import BundleValidationError, CrossModalBundleDir
from .config import CrossModalRecognitionConfig, save_cross_modal_config
from .scene import CrossModalRecognition


class MockRunDialog(QDialog):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Cross-Modal Mock Run")
        self._bundle: CrossModalBundleDir | None = None

        layout = QVBoxLayout(self)

        instructions = QLabel(
            "Local laptop mock run. After launch, press 0 to simulate animal present, "
            "L to simulate animal left, and click the images to choose."
        )
        instructions.setWordWrap(True)
        layout.addWidget(instructions)

        form = QFormLayout()
        layout.addLayout(form)

        bundle_row = QHBoxLayout()
        self._bundle_dir = QLineEdit()
        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(self._browse_bundle_dir)
        bundle_row.addWidget(self._bundle_dir)
        bundle_row.addWidget(browse_button)
        bundle_widget = QWidget()
        bundle_widget.setLayout(bundle_row)
        form.addRow("Bundle directory", bundle_widget)

        self._subject = QComboBox()
        form.addRow("Subject", self._subject)

        self._image_scale = QDoubleSpinBox()
        self._image_scale.setRange(0.1, 0.9)
        self._image_scale.setSingleStep(0.05)
        self._image_scale.setValue(0.5)
        form.addRow("Image scale", self._image_scale)

        self._gain = QDoubleSpinBox()
        self._gain.setRange(0.0, 4.0)
        self._gain.setSingleStep(0.1)
        self._gain.setValue(1.0)
        form.addRow("Audio gain", self._gain)

        self._wav_rate_policy = QComboBox()
        self._wav_rate_policy.addItems(["resample", "error"])
        form.addRow("WAV rate policy", self._wav_rate_policy)

        self._fixation_ms = QSpinBox()
        self._fixation_ms.setRange(0, 10_000)
        self._fixation_ms.setValue(300)
        form.addRow("Fixation (ms)", self._fixation_ms)

        self._trial_timeout_ms = QSpinBox()
        self._trial_timeout_ms.setRange(1_000, 120_000)
        self._trial_timeout_ms.setValue(10_000)
        form.addRow("Trial timeout (ms)", self._trial_timeout_ms)

        self._reward_duration_ms = QSpinBox()
        self._reward_duration_ms.setRange(1, 10_000)
        self._reward_duration_ms.setValue(500)
        form.addRow("Reward duration (ms)", self._reward_duration_ms)

        self._manual_reward_duration_ms = QSpinBox()
        self._manual_reward_duration_ms.setRange(1, 10_000)
        self._manual_reward_duration_ms.setValue(500)
        form.addRow("Manual reward (ms)", self._manual_reward_duration_ms)

        self._validation = QTextEdit()
        self._validation.setReadOnly(True)
        layout.addWidget(self._validation)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.Ok
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def accept(self) -> None:
        errors = self._validate()
        if errors:
            return

        assert self._bundle is not None
        subject = self._subject.currentText()

        save_cross_modal_config(
            CrossModalRecognitionConfig(
                bundle_dir=self._bundle_dir.text().strip(),
                image_scale=self._image_scale.value(),
                gain=self._gain.value(),
                wav_rate_policy=self._wav_rate_policy.currentText(),
                fixation_ms=self._fixation_ms.value(),
                trial_timeout_ms=self._trial_timeout_ms.value(),
                reward_duration_ms=self._reward_duration_ms.value(),
                manual_reward_duration_ms=self._manual_reward_duration_ms.value(),
            )
        )

        ConfigStore(get_mxbi_config_path(), MXBIModel).save(
            MXBIModel(
                mxbi_id="cross-modal-mock",
                rewarders=[MockRewarderModel(id=0, enabled=True)],
                detectors=[MockDetectorModel(id=0, enabled=True)],
            )
        )

        ConfigStore(get_config_session_path(), SessionConfig).save(
            SessionConfig(
                experimenter="mock",
                note="local mock run",
                auto_accept_timeout_seconds=0,
                animals=[
                    AnimalConfig(
                        rfid_id="mock-subject-0",
                        name=subject,
                        stage="crossmodalrecognition",
                        level=0,
                    )
                ],
            )
        )

        super().accept()

    def _browse_bundle_dir(self) -> None:
        bundle_dir = QFileDialog.getExistingDirectory(
            self,
            "Select cross-modal bundle directory",
            self._bundle_dir.text() or str(Path.cwd()),
        )
        if not bundle_dir:
            return
        self._bundle_dir.setText(bundle_dir)
        self._validate()

    def _validate(self) -> list[str]:
        errors: list[str] = []
        info_lines: list[str] = []
        self._bundle = None

        bundle_dir = self._bundle_dir.text().strip()
        if not bundle_dir:
            errors.append("Select a cross-modal bundle directory.")
        else:
            try:
                bundle = CrossModalBundleDir.from_dir_path(Path(bundle_dir))
                self._bundle = bundle
                self._load_subjects(bundle.subject_ids())
                if not self._subject.currentText():
                    errors.append("Select a subject.")
                else:
                    bundle.validate_selected_subjects([self._subject.currentText()])
                info_lines.append(
                    "Keyboard controls: 0 enter, L leave, R manual reward."
                )
            except BundleValidationError as error:
                errors.extend(error.errors)

        self._validation.setText("\n".join(info_lines + errors))
        return errors

    def _load_subjects(self, subjects: list[str]) -> None:
        current = self._subject.currentText()
        self._subject.blockSignals(True)
        self._subject.clear()
        self._subject.addItems(subjects)
        if current:
            index = self._subject.findText(current)
            if index >= 0:
                self._subject.setCurrentIndex(index)
        self._subject.blockSignals(False)


def configure_mock_run() -> bool:
    app = QApplication.instance()
    owns_app = app is None
    if owns_app:
        app = QApplication([])

    dialog = MockRunDialog()
    accepted = dialog.exec() == QDialog.DialogCode.Accepted

    if owns_app and app is not None:
        app.quit()

    return accepted


def main() -> None:
    set_base_path(Path.cwd())
    if not configure_mock_run():
        return

    scene_manager = SceneManager()
    scene_manager.register([CrossModalRecognition])

    game = init_gameloop(scene_manager)
    game.play()
