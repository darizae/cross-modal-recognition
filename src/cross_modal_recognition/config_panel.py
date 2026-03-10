from pathlib import Path

from mxbiflow.core import ConfigStore
from mxbiflow.core.path import get_config_session_path
from mxbiflow.models.session import SessionConfig
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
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
    QDoubleSpinBox,
)

from .bundle_dir import BundleValidationError, CrossModalBundleDir
from .config import (
    CrossModalRecognitionConfig,
    get_cross_modal_config_path,
)


class CrossModalConfigDialog(QDialog):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Cross-Modal Recognition")

        self._config_store = ConfigStore(
            get_cross_modal_config_path(),
            CrossModalRecognitionConfig,
        )
        self._session_config = ConfigStore(
            get_config_session_path(),
            SessionConfig,
        ).value

        self._selected_animals = [
            animal.name
            for animal in self._session_config.animals
            if animal.stage == "crossmodalrecognition"
        ]

        main_layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        main_layout.addLayout(form_layout)

        bundle_row = QHBoxLayout()
        self._bundle_dir = QLineEdit(self._config_store.value.bundle_dir)
        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(self._browse_bundle_dir)
        bundle_row.addWidget(self._bundle_dir)
        bundle_row.addWidget(browse_button)
        bundle_widget = QWidget()
        bundle_widget.setLayout(bundle_row)
        form_layout.addRow("Bundle directory", bundle_widget)

        self._subjects = QLabel(", ".join(self._selected_animals) or "None")
        self._subjects.setWordWrap(True)
        form_layout.addRow("Selected animals", self._subjects)

        self._image_scale = QDoubleSpinBox()
        self._image_scale.setRange(0.1, 0.9)
        self._image_scale.setSingleStep(0.05)
        self._image_scale.setValue(self._config_store.value.image_scale)
        form_layout.addRow("Image scale", self._image_scale)

        self._gain = QDoubleSpinBox()
        self._gain.setRange(0.0, 4.0)
        self._gain.setSingleStep(0.1)
        self._gain.setValue(self._config_store.value.gain)
        form_layout.addRow("Audio gain", self._gain)

        self._wav_rate_policy = QComboBox()
        self._wav_rate_policy.addItems(["resample", "error"])
        self._wav_rate_policy.setCurrentText(self._config_store.value.wav_rate_policy)
        form_layout.addRow("WAV rate policy", self._wav_rate_policy)

        self._fixation_ms = QSpinBox()
        self._fixation_ms.setRange(0, 10_000)
        self._fixation_ms.setValue(self._config_store.value.fixation_ms)
        form_layout.addRow("Fixation (ms)", self._fixation_ms)

        self._trial_timeout_ms = QSpinBox()
        self._trial_timeout_ms.setRange(1_000, 120_000)
        self._trial_timeout_ms.setValue(self._config_store.value.trial_timeout_ms)
        form_layout.addRow("Trial timeout (ms)", self._trial_timeout_ms)

        self._reward_duration_ms = QSpinBox()
        self._reward_duration_ms.setRange(1, 10_000)
        self._reward_duration_ms.setValue(self._config_store.value.reward_duration_ms)
        form_layout.addRow("Reward duration (ms)", self._reward_duration_ms)

        self._manual_reward_duration_ms = QSpinBox()
        self._manual_reward_duration_ms.setRange(1, 10_000)
        self._manual_reward_duration_ms.setValue(
            self._config_store.value.manual_reward_duration_ms
        )
        form_layout.addRow("Manual reward (ms)", self._manual_reward_duration_ms)

        self._validation = QTextEdit()
        self._validation.setReadOnly(True)
        main_layout.addWidget(self._validation)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.Ok
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        main_layout.addWidget(buttons)

        self._validate()

    def accept(self) -> None:
        config = self._result()
        errors = self._validate(config)
        if errors:
            return
        self._config_store.save(config)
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

    def _result(self) -> CrossModalRecognitionConfig:
        return CrossModalRecognitionConfig(
            bundle_dir=self._bundle_dir.text().strip(),
            image_scale=self._image_scale.value(),
            gain=self._gain.value(),
            wav_rate_policy=self._wav_rate_policy.currentText(),
            fixation_ms=self._fixation_ms.value(),
            trial_timeout_ms=self._trial_timeout_ms.value(),
            reward_duration_ms=self._reward_duration_ms.value(),
            manual_reward_duration_ms=self._manual_reward_duration_ms.value(),
        )

    def _validate(
        self,
        config: CrossModalRecognitionConfig | None = None,
    ) -> list[str]:
        config = config or self._result()
        errors: list[str] = []
        info_lines: list[str] = []

        if not self._selected_animals:
            errors.append(
                "Select at least one animal in the experiment wizard with stage 'crossmodalrecognition'."
            )

        if not config.bundle_dir:
            errors.append("Select a cross-modal bundle directory.")
        else:
            try:
                bundle = CrossModalBundleDir.from_dir_path(Path(config.bundle_dir))
                bundle.validate_selected_subjects(self._selected_animals)
                info_lines.append(f"Bundle subjects: {', '.join(bundle.subject_ids())}")
            except BundleValidationError as error:
                errors.extend(error.errors)

        text_lines = info_lines + errors if info_lines else errors
        self._validation.setText("\n".join(text_lines))
        return errors


def configure_cross_modal() -> bool:
    app = QApplication.instance()
    owns_app = app is None
    if owns_app:
        app = QApplication([])

    dialog = CrossModalConfigDialog()
    accepted = dialog.exec() == QDialog.DialogCode.Accepted

    if owns_app and app is not None:
        app.quit()

    return accepted
