# Cross-Modal User Guide 2.0

This guide shows how to install, set up, and run the cross-modal recognition task on macOS and Windows. It covers both supported ways to use the app:

- the normal run, which uses the standard MXBI setup wizard
- the laptop mock run, which lets you select a real bundle and simulate the task with keys and mouse clicks

If you follow this guide in order, you should be able to get from a fresh machine to a working run.

## What you need

- a Mac or a Windows computer
- internet access during setup
- the `mxbiflow` repository
- the `cross-modal-recognition` repository
- both repositories stored side by side in the same parent folder
- a valid cross-modal bundle folder

## Before you start

This project currently expects this folder layout:

### macOS example

```text
/Users/yourname/Documents/DPZ/
├── mxbiflow/
└── cross-modal-recognition/
```

### Windows example

```text
C:\DPZ\
├── mxbiflow\
└── cross-modal-recognition\
```

The two folders must be siblings.

Do not place one inside the other.

Do not rename them.

## 1) Open a terminal

### macOS

1. Open **Finder**.
2. Open **Applications**.
3. Open **Utilities**.
4. Open **Terminal**.

### Windows

1. Press the **Windows** key.
2. Type **PowerShell**.
3. Open **Windows PowerShell** or **Windows Terminal** with a PowerShell tab.

## 2) Install `uv`

`uv` is the tool this project uses to create the environment, install dependencies, and run the app.

### macOS

Run:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then close Terminal and open it again.

Verify:

```bash
uv --version
```

If the command is not found after reopening Terminal, run:

```bash
source "$HOME/.local/bin/env"
uv --version
```

### Windows

Run:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then close PowerShell and open it again.

Verify:

```powershell
uv --version
```

If the command is not found after reopening PowerShell, sign out of Windows and sign back in, then test again.

## 3) Prepare the folders

Place the repositories side by side.

### macOS example

```bash
cd ~/Documents
mkdir -p DPZ
cd DPZ
```

When you are done, this folder must contain:

```text
mxbiflow
cross-modal-recognition
```

### Windows example

```powershell
cd C:\
New-Item -ItemType Directory -Force C:\DPZ | Out-Null
cd C:\DPZ
```

When you are done, this folder must contain:

```text
mxbiflow
cross-modal-recognition
```

### Check that the layout is correct

#### macOS

```bash
cd ~/Documents/DPZ
ls
```

#### Windows

```powershell
cd C:\DPZ
dir
```

You should see both folders:

- `mxbiflow`
- `cross-modal-recognition`

## 4) Go into the app folder

### macOS

```bash
cd ~/Documents/DPZ/cross-modal-recognition
```

### Windows

```powershell
cd C:\DPZ\cross-modal-recognition
```

## 5) Install the app

Run:

```bash
uv sync
```

This command creates the local environment and installs what the app needs.

It can also download the required Python version automatically.

### Verify the install

Run:

```bash
uv run python --version
```

Then run:

```bash
uv run python -c "from cross_modal_recognition.main import main; print(main.__name__)"
```

The second command should print:

```text
main
```

If that works, the app is installed correctly.

## 6) Prepare your bundle

You need a cross-modal bundle folder.

If you need to create a bundle, use:

- [marmoset-dataset-preparation.vercel.app](https://marmoset-dataset-preparation.vercel.app/)

Create the bundle there, download it, unzip it, and then select the unzipped bundle folder in this app.

The bundle folder must contain:

- `dataset_meta.json`
- `manifest.json`
- `media/images/`
- `media/audio/`
- `trial_sets/<subject>/trials.json`

Important rules:

- the selected subject name must exactly match the animal name used in the app
- the bundle must be a normal folder, not a `.zip` file
- choose the bundle folder itself, not its parent folder

## 7) Run the app normally

Use this path when you want to go through the regular setup wizard.

Run:

```bash
uv run cross-modal-recognition
```

This opens:

1. the MXBI configuration panel
2. the experiment panel
3. the cross-modal configuration dialog

### 7.1 MXBI configuration panel

This panel configures the MXBI system.

For each device section, devices are added through the panel's context menu.

If you do not see an Add button:

- right-click inside the **Rewarders** area to add a rewarder
- right-click inside the **Detectors** area to add a detector

If you are testing on a laptop through the normal workflow:

- add a `mock` rewarder
- add a `mock` detector

When you are done, press **Continue**.

### 7.2 Experiment panel

This panel configures the session and animals.

You must add at least one animal.

For any animal that should run this task:

- set the animal name to a bundle subject name
- set the stage to `crossmodalrecognition`

Important:

- the stage name is exactly `crossmodalrecognition`
- the animal name must exactly match a subject inside the selected bundle

When you are done, press **Continue**.

### 7.3 Cross-modal configuration dialog

This dialog collects the task-specific settings.

You must:

1. choose the bundle directory
2. check that the selected animals are correct
3. adjust settings if needed
4. press **OK**

The dialog saves:

- the selected bundle folder
- image scale
- audio gain
- WAV rate policy
- fixation time
- trial timeout
- reward duration
- manual reward duration

If the dialog shows errors, fix them before continuing.

### 7.4 Start the task

After the windows close, the app opens the main task screen.

The task does not start from a button.

It starts when the detector reports that the configured animal is present.

#### If you are using a real detector

Present the configured animal to the detector.

When the detector recognizes that animal, the cross-modal task should start automatically.

#### If you are using a mock detector in the normal workflow

Use these keys:

- `0` simulates the first configured animal entering
- `1` simulates the second configured animal entering
- `2` simulates the third configured animal entering
- `3` simulates the fourth configured animal entering
- `4` simulates the fifth configured animal entering
- `5` simulates the sixth configured animal entering
- `l` simulates the current animal leaving

If you configured only one animal, press `0`.

### 7.5 Interact with the trial

During a trial:

- click the left image to choose the left side
- click the right image to choose the right side
- press `r` to trigger a manual reward

## 8) Run the laptop mock workflow

Use this path when you want a simple local test on a laptop without the full wizard flow.

Run:

```bash
uv run cross-modal-recognition-mock
```

This opens the **Cross-Modal Mock Run** window.

### 8.1 Fill the mock-run form

You must:

1. choose a real bundle folder
2. choose a subject from that bundle
3. keep or adjust the task settings
4. press **OK**

This launcher writes local mock config files inside the `cross-modal-recognition` repo only.

It does not change the `mxbiflow` repo.

### 8.2 Mock-run controls

Once the task window opens:

- `0` simulates the selected subject entering
- `l` simulates the subject leaving
- `r` gives a manual reward
- mouse click on the left image chooses left
- mouse click on the right image chooses right

Recommended first test:

1. launch the mock run
2. choose a valid bundle
3. choose one subject
4. press `0`
5. click one of the images
6. press `l`

## 9) What files are written

### Config files

The app writes these config files inside `cross-modal-recognition/config/`:

- `mxbi.json`
- `session.json`
- `cross_modal_recognition.json`

### Trial output

Each trial writes both of these files:

- `data/<YYYYMMDD>/<session_id>/<animal>/cross_modal_recognition.jsonl`
- `data/<YYYYMMDD>/<session_id>/<animal>/cross_modal_recognition.csv`

### Trial cursor state

The current position in the bundle is stored in:

- `.mxbiflow/state/cross_modal_recognition/cross_modal_cursor.json`

This means repeated runs continue from the next bundle trial for that bundle and subject.

## 10) What the task saves per trial

Each trial record includes:

- session identity
- subject identity
- partner identity
- trial ID and number
- audio stimulus identity and file path
- left and right image identity and file paths
- correct side
- chosen side
- chosen identity
- outcome
- timeout state
- aborted state
- click position
- timestamps and latency

For the full saved-data description, see:

- [data_contract.md](/Users/danie/repos/DPZ/cross-modal-recognition/docs/data_contract.md)

## 11) Troubleshooting

### `uv` is not recognized

#### macOS

1. close Terminal
2. open it again
3. run:

   ```bash
   source "$HOME/.local/bin/env"
   uv --version
   ```

#### Windows

1. close PowerShell
2. open it again
3. run:

   ```powershell
   uv --version
   ```

If that still fails, sign out of Windows and sign back in.

### `uv sync` fails because `mxbiflow` cannot be found

Check the folder layout again.

`mxbiflow` must be a sibling of `cross-modal-recognition`.

Correct:

```text
parent-folder/
├── mxbiflow/
└── cross-modal-recognition/
```

Wrong:

```text
cross-modal-recognition/
└── mxbiflow/
```

### The bundle is rejected

Common causes:

- you selected the wrong folder
- the folder is still zipped
- the bundle is missing required files
- the subject names in the bundle do not match the configured animal names

### The subject does not appear in the mock-run subject list

The selected folder is not a valid bundle, or the bundle does not list that subject in `dataset_meta.json`.

### The task window opens but the trial does not start

The app is waiting for an animal-entered event.

Use one of these:

- present the real animal to the detector
- press `0` in mock mode
- press `0` in the normal workflow if you are using a mock detector and only one animal is configured

### The wrong subject starts

The key mapping follows the animal order from the session setup.

- first animal = `0`
- second animal = `1`
- third animal = `2`
- and so on

### No output files appear

Check:

1. that a trial actually started
2. that you made a response or waited for timeout
3. that you are looking in:

   - `data/<date>/<session_id>/<animal>/`

### The task refuses the selected animal

In the normal workflow:

- the animal name in the experiment panel must exactly match a bundle subject
- the animal stage must be `crossmodalrecognition`

### The dialog shows validation errors and will not continue

Read the full text in the dialog.

Fix the specific problem it reports.

The most common causes are:

- no bundle selected
- invalid bundle structure
- selected animal names not found in the bundle

## 12) Quick start

### Quick start for macOS mock run

```bash
cd ~/Documents/DPZ/cross-modal-recognition
uv sync
uv run cross-modal-recognition-mock
```

Then:

1. choose the bundle folder
2. choose the subject
3. press **OK**
4. press `0`
5. click an image

### Quick start for Windows mock run

```powershell
cd C:\DPZ\cross-modal-recognition
uv sync
uv run cross-modal-recognition-mock
```

Then:

1. choose the bundle folder
2. choose the subject
3. press **OK**
4. press `0`
5. click an image

## 13) Related documents

- [bundle_contract.md](/Users/danie/repos/DPZ/cross-modal-recognition/docs/bundle_contract.md)
- [data_contract.md](/Users/danie/repos/DPZ/cross-modal-recognition/docs/data_contract.md)
