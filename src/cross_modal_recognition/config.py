from pathlib import Path
from typing import Literal

from mxbiflow import get_base_path
from mxbiflow.core import ConfigStore
from pydantic import BaseModel, Field

from .constants import CONFIG_FILENAME


class CrossModalRecognitionConfig(BaseModel):
    bundle_dir: str = Field(default="")
    image_scale: float = Field(default=0.5, ge=0.1, le=0.9)
    gain: float = Field(default=1.0, ge=0.0, le=4.0)
    wav_rate_policy: Literal["resample", "error"] = "resample"
    fixation_ms: int = Field(default=300, ge=0, le=10_000)
    trial_timeout_ms: int = Field(default=10_000, ge=1_000, le=120_000)
    reward_duration_ms: int = Field(default=500, ge=1, le=10_000)
    manual_reward_duration_ms: int = Field(default=500, ge=1, le=10_000)


def get_cross_modal_config_path() -> Path:
    return get_base_path() / "config" / CONFIG_FILENAME


def load_cross_modal_config() -> CrossModalRecognitionConfig:
    return ConfigStore(
        get_cross_modal_config_path(),
        CrossModalRecognitionConfig,
    ).value


def save_cross_modal_config(config: CrossModalRecognitionConfig) -> None:
    ConfigStore(
        get_cross_modal_config_path(),
        CrossModalRecognitionConfig,
    ).save(config)
