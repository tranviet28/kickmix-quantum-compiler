# Kickmix Quantum Compiler

Reversible circuit synthesizer, Toffoli-count peephole optimizer, classical bitstring/phase fuzz verifier, and submission packager for Kaggle's **Google Quantum AI — Verifiable Quantum Circuit Compilation** (`$150,000 USD` prize pool, deadline Jan 20, 2027).

## Components
- **`KickmixCircuit` (`compiler.py`)**: Exact classical simulator for the kickmix gate set (`X`, `CX`, `CCX`/Toffoli, `PHASE`) with O(gates) randomized fuzz verification.
- **Peephole Optimizer**: Canonicalizes symmetric Toffoli controls, cancels adjacent self-inverse gates, and fuses diagonal phase rotations.
- **Reversible Primitives**: Ancilla-clean ripple-carry adder (`build_reversible_adder`) and fixed-point inverse square root LUT (`build_invsqrt_lut_circuit`) targeting Benchmark I (`invsqrt`) & Benchmark II (`dqi`).
- **Submission Packager**: Exports `.kmx` JSON IR archives into a Kaggle-ready `.zip` bundle.

## Verification
```bash
python -m unittest discover -s tests -v
```
