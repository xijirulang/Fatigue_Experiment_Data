from __future__ import annotations

import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
RUNTIME_ROOT = PROJECT_ROOT / ".runtime"
MNE_FAKE_HOME_ROOT = RUNTIME_ROOT / "mne_home_root"
MNE_DATA_ROOT = RUNTIME_ROOT / "mne_data"
JOBLIB_TEMP_ROOT = RUNTIME_ROOT / "joblib_temp"


def prepare_eeg_runtime_env() -> dict[str, str]:
    """Route MNE-related runtime files into the workspace.

    MNE on Windows defaults to writing config files under USERPROFILE\\.mne,
    which is inconvenient in this workspace and may hit permission limits.
    We set a project-local fake home directory before importing MNE.
    """

    for path in (RUNTIME_ROOT, MNE_FAKE_HOME_ROOT, MNE_DATA_ROOT, JOBLIB_TEMP_ROOT):
        path.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault("_MNE_FAKE_HOME_DIR", str(MNE_FAKE_HOME_ROOT))
    os.environ.setdefault("MNE_DATA", str(MNE_DATA_ROOT))
    os.environ.setdefault("JOBLIB_TEMP_FOLDER", str(JOBLIB_TEMP_ROOT))

    return {
        "PROJECT_ROOT": str(PROJECT_ROOT),
        "_MNE_FAKE_HOME_DIR": os.environ["_MNE_FAKE_HOME_DIR"],
        "MNE_DATA": os.environ["MNE_DATA"],
        "JOBLIB_TEMP_FOLDER": os.environ["JOBLIB_TEMP_FOLDER"],
    }


if __name__ == "__main__":
    for key, value in prepare_eeg_runtime_env().items():
        print(f"{key}={value}")
