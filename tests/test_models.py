import unittest

from cross_modal_recognition.models import (
    CrossModalOutcome,
    TrialResult,
    build_result_record,
)
from cross_modal_recognition.trial_schema import Trial


class ModelsTest(unittest.TestCase):
    def test_build_result_record_marks_correct_choice(self) -> None:
        trial = Trial.model_validate(
            {
                "trial_id": "t1",
                "trial_number": 1,
                "subject_id": "test",
                "partner_id": "partner",
                "call_identity_id": "partner",
                "call_category": "phee",
                "is_partner_call": True,
                "other_identity_id": "other",
                "other_category": "twitter",
                "partner_side": "left",
                "correct_side": "left",
                "audio_identity_id": "partner",
                "audio_index": 0,
                "audio_path": "media/audio/partner.wav",
                "left_image_identity_id": "partner",
                "left_image_index": 0,
                "left_image_path": "media/images/partner.png",
                "right_image_identity_id": "other",
                "right_image_index": 0,
                "right_image_path": "media/images/other.png",
                "seed": "seed-1"
            }
        )

        record = build_result_record(
            timestamp=10.0,
            session_id=4,
            trial=trial,
            result=TrialResult("left", 12.0, 10, 20),
            trial_start_time=11.0,
        )

        self.assertEqual(record.outcome, CrossModalOutcome.CORRECT)
        self.assertEqual(record.chosen_identity_id, "partner")
        self.assertEqual(record.latency_sec, 1.0)


if __name__ == "__main__":
    unittest.main()
