import json
import tempfile
import unittest
from pathlib import Path

from cross_modal_recognition.bundle_dir import BundleValidationError, CrossModalBundleDir


def build_bundle(root: Path) -> None:
    (root / "media" / "images").mkdir(parents=True)
    (root / "media" / "audio").mkdir(parents=True)
    (root / "trial_sets" / "test").mkdir(parents=True)
    (root / "dataset_meta.json").write_text(
        json.dumps(
            {
                "dataset_id": "bundle-1",
                "created_at": "2026-03-10T00:00:00Z",
                "source_data_dir_label": "source",
                "subjects": ["test"],
                "seed_policy": {},
                "generator_config": {},
                "counts": {}
            }
        ),
        encoding="utf-8",
    )
    (root / "manifest.json").write_text(
        json.dumps(
            {
                "meta": {},
                "identities": [
                    {
                        "id": "partner",
                        "imageExemplars": [
                            {
                                "index": 0,
                                "relativePath": "media/images/partner.png",
                                "fileName": "partner.png"
                            }
                        ],
                        "audioExemplars": [
                            {
                                "index": 0,
                                "relativePath": "media/audio/partner.wav",
                                "fileName": "partner.wav"
                            }
                        ]
                    },
                    {
                        "id": "other",
                        "imageExemplars": [
                            {
                                "index": 0,
                                "relativePath": "media/images/other.png",
                                "fileName": "other.png"
                            }
                        ],
                        "audioExemplars": []
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    (root / "trial_sets" / "test" / "trials.json").write_text(
        json.dumps(
            {
                "meta": {"subjectId": "test"},
                "trials": [
                    {
                        "trialId": "t1",
                        "trialNumber": 1,
                        "subjectId": "test",
                        "partnerId": "partner",
                        "callIdentityId": "partner",
                        "callCategory": "phee",
                        "isPartnerCall": True,
                        "otherIdentityId": "other",
                        "otherCategory": "twitter",
                        "partnerSide": "left",
                        "correctSide": "left",
                        "audio": {
                            "identityId": "partner",
                            "exemplarIndex": 0,
                            "path": "media/audio/partner.wav"
                        },
                        "leftImage": {
                            "identityId": "partner",
                            "exemplarIndex": 0,
                            "path": "media/images/partner.png"
                        },
                        "rightImage": {
                            "identityId": "other",
                            "exemplarIndex": 0,
                            "path": "media/images/other.png"
                        },
                        "seed": "seed-1"
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    for path in (
        root / "media" / "images" / "partner.png",
        root / "media" / "images" / "other.png",
        root / "media" / "audio" / "partner.wav",
    ):
        path.write_bytes(b"placeholder")


class BundleDirTest(unittest.TestCase):
    def test_load_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_bundle(root)
            bundle = CrossModalBundleDir.from_dir_path(root)

            self.assertEqual(bundle.subject_ids(), ["test"])
            self.assertEqual(bundle.load_trials("test")[0].trial_id, "t1")

    def test_missing_subject_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_bundle(root)
            bundle = CrossModalBundleDir.from_dir_path(root)

            with self.assertRaises(BundleValidationError):
                bundle.validate_selected_subjects(["missing"])


if __name__ == "__main__":
    unittest.main()
