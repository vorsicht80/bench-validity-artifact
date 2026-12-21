# False Positives in A/B Microbenchmark Comparisons: Effects of Sample Order, Process Lifetime, and Pairing — measurement artifact

Scripts, kernels, raw measurements and analysis output
for the study of false-positive inflation in A/B microbenchmarking (A/A
comparisons with byte-identical binaries; collection order, number of
processes, pairing in the test). The accompanying paper is in preparation.

## Layout

| Path | Content |
|---|---|
| `kernels/` | Benchmark kernels: Google Benchmark (`kernels.cc`; `kernels_gate.cc` adds the gate used for persistent-process alternation), JMH (`Kernels.java`), pyperf (`kernels_pyperf.py`) |
| `scripts/run_*` | Live-run drivers (one per experiment), Slurm wrappers (`*.sh`) |
| `scripts/analyze_*`, `scripts/*.py` | Analysis: replay and live false-positive rates, round-paired bootstrap, randomization test, K5-excluded and per-kernel interaction, cost table, figures |
| `prereg/` | Pre-registration records, lightly redacted (see `prereg/README.md`) |
| `data/live/<run>/raw.jsonl` | One JSON row per (round, design, effect, kernel): samples of version A and B, load average, host, validity flag |
| `data/traces/` | Continuous traces (1200 samples each) used for replay |
| `analysis_output/` | Text output of the analysis scripts as used in the paper |

## Run IDs (paper Table 1)

L1 `b1d_shared`, L2 `b1d_excl`, L3 `b1d_w_shared` (second CPU model), L4 `b1c_shared`,
L5 `b1c_excl`, L6 `b1h_jshared` (JMH), L7 `b1h_jexcl` (JMH), L8 `b1i_shared`,
L9 `b1i_excl` (fixed iteration counts, includes the persistent-process cell),
L10 `b1k_shared`, L11-L14 `b1m_h_cpu04/05/07/08`, L15 `b1n_excl` (placement control),
L16, L17 `b1p_shared`, `b1p_excl` (calibrated versus fixed iteration counts; rows also contain `IA`, `IB`, the iteration counts).

## Which script produces what

| Paper item | Script |
|---|---|
| Live rates and steps (Tables 4, 5, 9; Fig. 2) | `analyze_b1d.py`, `analyze_b1c.py`, `analyze_b1h.py`, `analyze_b1k.py`, `make_figs.py` |
| Round-paired differences (Tables 6, 8) | `analyze_diffci.py` |
| Factorial rerun (Tables 5, 6) | `analyze_b1i.py` |
| Host comparison | `analyze_b1m.py`, `analyze_b1m_fpr.py` |
| Placement control | `analyze_b1n.py` |
| Randomization test | `analyze_rand.py`, `analyze_rand2.py` |
| Per-kernel / without-K5 interaction, label-sign check | `analyze_sens.py` |
| Cost table | `analyze_cost.py` |
| Per-process offset (sign consistency) | `analyze_offset.py` |
| Iteration calibration test | `analyze_b1p.py`, `analyze_b1p_int.py` |
| Replay, predictor, misclassification (Tables 2, 3; Fig. 3) | `analyze_b1_v2.py`, `misclass_b1.py`, `sim_model.py`, `analyze_negr.py` |

Output of each script as used in the paper is in `analysis_output/`.

## Notes

- The pre-registration records in `prereg/` are lightly redacted copies; the
  repository history itself does not prove when they were written.
- Scripts were written for one Slurm cluster; absolute paths were replaced by
  `/path/to/bv0` and `/path/to/output` and must be adapted. Binaries
  (Google Benchmark 1.10.0 scaled builds, JMH 1.37 classes) are not included;
  `scripts/build_*.sh` rebuild them.
- Host names in the data are cluster node names; load averages are those of the
  node at the start of each design cell.
- Live runs used a non-exclusive job on a node shared with other users
  ("shared"), a job that held a whole node ("exclusive"), or a quiet
  non-exclusive host (L11-L14); see the paper for the definitions.
- Rows with `"ok": false` are excluded by the analysis scripts.
