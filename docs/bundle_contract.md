# Bundle Contract

The cross-modal bundle directory must contain:

- `dataset_meta.json`
- `manifest.json`
- `media/images/`
- `media/audio/`
- `trial_sets/<subject>/trials.json`

Validation rules:

- trial media paths must remain inside the bundle root
- media paths must match the bundle path case exactly
- bundle subject IDs must match the selected animal names from the session wizard
- each subject trial set must contain a non-empty `trials` array
