import math
import tempfile
import unittest
import zipfile
from pathlib import Path

from compiler import (
    KickmixCircuit,
    build_invsqrt_lut_circuit,
    build_reversible_adder,
    fuzz_verify_adder,
    package_submission_zip,
)


class KickmixCompilerTests(unittest.TestCase):
    def test_peephole_optimizer_cancels_self_inverse_and_merges_phases(self) -> None:
        qc = KickmixCircuit(3)
        qc.x(0)
        qc.x(0)
        qc.ccx(0, 1, 2)
        qc.ccx(1, 0, 2)  # same controls after canonical sort
        qc.phase(2, math.pi / 4)
        qc.phase(2, math.pi / 4)
        opt = qc.optimize()
        self.assertEqual(len(opt.gates), 1)
        self.assertEqual(opt.gates[0].op, "PHASE")
        self.assertAlmostEqual(opt.gates[0].angle, math.pi / 2, places=9)

    def test_reversible_adder_fuzz_passes_with_zero_dirty_ancillas(self) -> None:
        for bits in (3, 4, 6):
            qc = build_reversible_adder(bits)
            passed, total = fuzz_verify_adder(qc, bits, trials=64, seed=100 + bits)
            self.assertEqual(passed, total)

    def test_invsqrt_lut_matches_fixed_point_oracle_and_cleans_ancilla(self) -> None:
        qc = build_invsqrt_lut_circuit(in_bits=2, out_bits=4)
        scale = 1 << 3
        for x in range(1, 4):
            inp = [x & 1, (x >> 1) & 1, 0, 0, 0, 0, 0]
            out, _ = qc.simulate(inp)
            got_y = sum(out[2 + j] << j for j in range(4))
            expected_y = int(round(scale / math.sqrt(x)))
            self.assertEqual(got_y, expected_y)
            self.assertEqual(out[6], 0)  # ancilla cleanly uncomputed

    def test_submission_zip_packager_emits_required_artifacts(self) -> None:
        invsqrt = build_invsqrt_lut_circuit(2, 4)
        adder = build_reversible_adder(4)
        with tempfile.TemporaryDirectory() as td:
            zpath = package_submission_zip(
                {"invsqrt.kmx": invsqrt, "dqi.kmx": adder},
                Path(td) / "submission.zip",
            )
            with zipfile.ZipFile(zpath, "r") as zf:
                self.assertEqual(sorted(zf.namelist()), ["dqi.kmx", "invsqrt.kmx"])


if __name__ == "__main__":
    unittest.main()
