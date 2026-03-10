from dataclasses import dataclass
from enum import StrEnum, auto
from typing import Literal

from pydantic import BaseModel

from .trial_schema import Trial


ChoiceSide = Literal["left", "right"]


class CrossModalOutcome(StrEnum):
    CORRECT = auto()
    INCORRECT = auto()
    TIMEOUT = auto()
    ABORTED = auto()


@dataclass
class TrialResult:
    chosen_side: ChoiceSide | None
    choice_time: float | None
    choice_x: int | None
    choice_y: int | None
    timeout: bool = False
    cancelled: bool = False


class CrossModalResultRecord(BaseModel):
    timestamp: float
    session_id: int | None
    subject_id: str
    partner_id: str
    trial_id: str
    trial_number: int
    call_identity_id: str
    call_category: str
    is_partner_call: bool
    other_identity_id: str
    other_category: str
    partner_side: str
    correct_side: str
    audio_identity_id: str
    audio_index: int
    audio_path: str
    left_image_identity_id: str
    left_image_index: int
    left_image_path: str
    right_image_identity_id: str
    right_image_index: int
    right_image_path: str
    chosen_side: str | None
    chosen_identity_id: str | None
    outcome: CrossModalOutcome
    trial_start_time: float | None
    choice_time: float | None
    latency_sec: float | None
    choice_x: int | None
    choice_y: int | None
    aborted: bool
    timeout: bool


def build_result_record(
    *,
    timestamp: float,
    session_id: int | None,
    trial: Trial,
    result: TrialResult,
    trial_start_time: float | None,
) -> CrossModalResultRecord:
    if result.timeout:
        outcome = CrossModalOutcome.TIMEOUT
    elif result.cancelled:
        outcome = CrossModalOutcome.ABORTED
    elif result.chosen_side == trial.correct_side:
        outcome = CrossModalOutcome.CORRECT
    else:
        outcome = CrossModalOutcome.INCORRECT

    if result.chosen_side == "left":
        chosen_identity_id = trial.left_image_identity_id
    elif result.chosen_side == "right":
        chosen_identity_id = trial.right_image_identity_id
    else:
        chosen_identity_id = None

    latency_sec = None
    if (
        trial_start_time is not None
        and result.choice_time is not None
        and not result.timeout
    ):
        latency_sec = result.choice_time - trial_start_time

    return CrossModalResultRecord(
        timestamp=timestamp,
        session_id=session_id,
        subject_id=trial.subject_id,
        partner_id=trial.partner_id,
        trial_id=trial.trial_id,
        trial_number=trial.trial_number,
        call_identity_id=trial.call_identity_id,
        call_category=trial.call_category,
        is_partner_call=trial.is_partner_call,
        other_identity_id=trial.other_identity_id,
        other_category=trial.other_category,
        partner_side=trial.partner_side,
        correct_side=trial.correct_side,
        audio_identity_id=trial.audio_identity_id,
        audio_index=trial.audio_index,
        audio_path=trial.audio_path,
        left_image_identity_id=trial.left_image_identity_id,
        left_image_index=trial.left_image_index,
        left_image_path=trial.left_image_path,
        right_image_identity_id=trial.right_image_identity_id,
        right_image_index=trial.right_image_index,
        right_image_path=trial.right_image_path,
        chosen_side=result.chosen_side,
        chosen_identity_id=chosen_identity_id,
        outcome=outcome,
        trial_start_time=trial_start_time,
        choice_time=result.choice_time,
        latency_sec=latency_sec,
        choice_x=result.choice_x,
        choice_y=result.choice_y,
        aborted=result.cancelled,
        timeout=result.timeout,
    )
