import subprocess
import sys

import openneuroindex


def test_package_has_version():
    assert openneuroindex.__version__ == "0.1.0"


def test_module_entrypoint_runs():
    result = subprocess.run(
        [sys.executable, "-m", "openneuroindex", "modalities", "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert '"EEG"' in result.stdout
