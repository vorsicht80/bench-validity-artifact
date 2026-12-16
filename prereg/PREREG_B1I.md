# PREREG B1i — 2x2 factorial (order x process) with persistent processes (registered 2026-12-15, before any B1i data)
Motivation (reviews 2026-12-15): the stepwise comparison follows one path (process, then order, then test). The cell "randomized order within pairs, but one persistent process per side" is missing, so process x order interaction cannot be estimated.
Design (Google Benchmark 1.10.0, gate build of the same kernels K1,K2,K4,K5, scale 1.00 for A and for B in A/A, 1.05 for B in the real-change arm; fixed iteration counts K1 11000, K2 230, K4 4100, K5 1730 per sample, chosen from earlier medians to give about 0.1 s; 10 samples per side; 40 rounds; design x effect order random per round; same harness code for all four cells):
- SEQ_1proc: one process per side and kernel, 10 repetitions, A then B.
- SEQ_nproc: one process per sample, all A samples then all B samples.
- INT1r: one process per sample, random order within each of the 10 pairs.
- INT1r_1proc (new): one persistent process per side and kernel; the two processes alternate one repetition at a time in random order per pair; a gate (blocking read on a pipe at the start of every benchmark invocation) parks the idle process, so only one process runs at any time.
Regimes: one shared node and one exclusive node (cpu partition, exclusive node one at a time).
Tests: Mann-Whitney U for all cells; paired Wilcoxon also for the two INT cells. Differences are reported as round-paired cluster-bootstrap CIs (analyze_diffci.py).
Contrasts: process at sequential = SEQ_1proc - SEQ_nproc; process at interleaved = INT1r_1proc - INT1r; order at nproc = SEQ_nproc - INT1r; order at 1proc = SEQ_1proc - INT1r_1proc; interaction = (process at sequential) - (process at interleaved).
Readings fixed now:
(I1) The interaction is called nonzero for a node only if its 95% CI excludes 0; otherwise the paper keeps "not independent shares" as a caveat without a claimed interaction.
(I2) INT1r_1proc is called a usable lower-cost interleaved design on a node if its pooled A/A FPR with the paired test is <= 8% on that node; otherwise the paper reports it as a boundary.
(I3) "Interleaving alone removes the process effect" is claimed only if INT1r_1proc pooled MWU FPR <= INT1r pooled MWU FPR + 5 points on that node.
(I4) Power: INT1r_1proc with the paired test at scale 1.05 for K2 and K4 >= 0.8 on each node.
Sanity checks (invalid run otherwise): every INT1r_1proc process yields exactly 10 repetitions; ok=true for all rows; the gate protocol never lets two kernels of the same pair run concurrently (by construction: the controller releases one process and waits for its next gate or exit before releasing the other).
Not met => reported as a boundary of the claim; failure is not described as impossibility. Results and any erratum go in separate notes below this line; this section is not edited after data collection.

## Results (2026-12-15; analyze_b1i.py, analyze_diffci.py; 40 rounds, 0 invalid rows; shared cpu09 load1 12-33, exclusive cpu06 load1 0-1)
Pooled A/A FPR (MWU unless stated): shared SEQ_1proc 43.1, SEQ_nproc 45.6, INT1r 1.3 (paired 5.6), INT1r_1proc 3.1 (paired 11.9); exclusive SEQ_1proc 40.6, SEQ_nproc 5.6, INT1r 4.4 (paired 2.5), INT1r_1proc 22.5 (paired 26.9; K5_memcpy 0.80/0.82).
Round-paired differences (pts, 95% CI): shared process(seq) -2.5 [-14.4,+9.4], order(nproc) +44.4 [+35.0,+53.8], process(int) +1.9 [-1.2,+5.0], interaction -4.4 [-15.6,+7.5]; exclusive process(seq) +35.0 [+28.1,+41.9], order(nproc) +1.2 [-3.8,+6.2], process(int) +18.1 [+13.1,+23.1], order(1proc) +18.1 [+11.2,+25.6], interaction +16.9 [+8.1,+26.2].
Readings: (I1) met on the exclusive node (CI excludes 0), not on the shared node. (I2) NOT met on either node (paired FPR 11.9 shared, 26.9 exclusive): persistent-process alternation is not a usable design in this harness. (I3) met on the shared node (3.1 vs 1.3), NOT met on the exclusive node (22.5 vs 4.4). (I4) met (K2 and K4 power 1.00 on both nodes).
Notes: the shared-node process effect in this run (-2.5) differs from the main live run (+19.4 [+8.8,+30.6]); shared-node process effect is therefore not stable across runs (CPU2 +18.1, JMH 0.0). Harness differs from the main run (gate build, fixed iteration counts), so absolute rates differ slightly.
