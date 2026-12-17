import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class RetiredSetup(unittest.TestCase):
    def test_removed_routes_cannot_launch_a_previous_installation(self):
        launcher = Path(__file__).resolve().parents[1]/'scripts/acq_edit.py'
        with tempfile.TemporaryDirectory() as home:
            for args in ('onboard premiere-panel', 'onboard premiere', '--engine premiere doctor',
                         'delivery login', 'onboard delivery', 'onboard resolve', 'handoff p premiere'):
                result = subprocess.run([sys.executable, str(launcher), *args.split()],
                    env={**os.environ, 'HOME':home, 'ACQ_EDIT_HOME':home}, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(list(Path(home).iterdir()))
