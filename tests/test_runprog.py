import os
from pathlib import Path
import subprocess
import tempfile
import unittest


RUNPROG = Path(__file__).resolve().parents[1] / "runprog"


class RunprogTest(unittest.TestCase):
    def test_direct_and_nested_output(self):
        with tempfile.TemporaryDirectory() as home:
            work = Path(home) / "cylc-run/u-test/run28/work"
            direct = work / "19591201T0000Z/atmos_main/pe_output"
            nested = work / "lm_um_fcst/19591201T0000Z/pe_output/dm641"
            older = work / "lm_um_fcst/19591101T0000Z/pe_output/dm641"
            for directory in (direct, nested, older):
                directory.mkdir(parents=True)
            (direct / "atmos.fort6.pe0").write_text(
                "Atm_Step: Timestep 1 Model time: direct\n"
                "Atm_Step: Timestep 2 Model time: direct\n"
            )
            (nested / "run29.fort6.pe00").write_text(
                "Atm_Step: Timestep 0 Model time: nested\n"
                "Atm_Step: Timestep 3 Model time: nested\n"
            )
            (older / "run28.fort6.pe00").write_text(
                "Atm_Step: Timestep 99 Model time: older\n"
            )
            result = subprocess.run(
                [str(RUNPROG), "u-test", "28"],
                env={**os.environ, "HOME": home},
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn("Atm_Step: Timestep 2 Model time: direct", result.stdout)
            self.assertIn("Atm_Step: Timestep 3 Model time: nested", result.stdout)
            self.assertNotIn("Model time: older", result.stdout)

    def test_missing_timestep(self):
        with tempfile.TemporaryDirectory() as home:
            output = (
                Path(home)
                / "cylc-run/u-test/run28/work/19591201T0000Z/lm_um_fcst/pe_output/dm641"
            )
            output.mkdir(parents=True)
            (output / "run29.fort6.pe00").write_text("No timestep yet\n")
            result = subprocess.run(
                [str(RUNPROG), "u-test", "28"],
                env={**os.environ, "HOME": home},
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn("Timestep info not found", result.stdout)


if __name__ == "__main__":
    unittest.main()
