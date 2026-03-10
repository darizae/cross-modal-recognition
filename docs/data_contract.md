# Data Contract

## Inputs

### Bundle directory

- `dataset_meta.json`
- `manifest.json`
- `media/images/*`
- `media/audio/*`
- `trial_sets/<subject>/trials.json`

### Runtime config

- `config/cross_modal_recognition.json`
- `config/session.json`
- `config/mxbi.json`

## Session config requirements

- animal `name` must match a bundle subject ID
- animal `stage` must be `crossmodalrecognition`
- `rfid_id` is only used to map detector events to that animal

## Trial log outputs

Per trial, the app writes:

- `data/<YYYYMMDD>/<session_id>/<animal>/cross_modal_recognition.jsonl`
- `data/<YYYYMMDD>/<session_id>/<animal>/cross_modal_recognition.csv`

Each record contains:

- session and subject identity: `session_id`, `subject_id`, `partner_id`
- trial identity: `trial_id`, `trial_number`
- stimulus identity: `call_identity_id`, `call_category`, `audio_identity_id`, `audio_index`, `audio_path`
- image identity: `left_image_identity_id`, `left_image_index`, `left_image_path`, `right_image_identity_id`, `right_image_index`, `right_image_path`
- task semantics: `is_partner_call`, `other_identity_id`, `other_category`, `partner_side`, `correct_side`
- response data: `chosen_side`, `chosen_identity_id`, `choice_x`, `choice_y`
- outcome data: `outcome`, `aborted`, `timeout`
- timing data: `timestamp`, `trial_start_time`, `choice_time`, `latency_sec`

## Cursor persistence

The next trial index per `(bundle_root, subject_id)` is stored at:

- `.mxbiflow/state/cross_modal_recognition/cross_modal_cursor.json`

This means repeated runs continue through the real bundle instead of restarting from trial 1.
