# PREREG B1n — NUMA/placement control on an exclusive node (registered 2026-12-15, before any B1n data)
Question: is the idle-node process effect (SEQ_1proc high, SEQ_nproc low) and the persistent-process failure (INT1r_1proc high) caused by processes landing on different sockets/NUMA nodes?
Design: one exclusive cpu-partition node (2 NUMA nodes, 24 logical CPUs each, interleaved numbering), the same gate build and fixed iteration counts as B1i, A/A only (effect 1.00), kernels K1,K2,K4,K5, 40 rounds, designs SEQ_1proc, SEQ_nproc, INT1r, INT1r_1proc, and four placement conditions applied to every benchmark process: unpinned; samenode (numactl --cpunodebind=0 --membind=0, A and B); onecore (taskset -c 0 plus --membind=0, A and B); crossnode (A on node 0, B on node 1, cpunodebind and membind; a positive control for a placement offset). Order of (design, condition) combinations random per round. Pinning is applied only because the node is exclusive. CPU map (numactl -H, lscpu -e) is saved with the data; the controller is not pinned.
Tests and intervals: Mann-Whitney and paired Wilcoxon, cluster bootstrap over rounds, round-paired CIs for differences between conditions.
Readings fixed now (judged on pooled FPR over kernels, MWU, per design):
(N1) Placement explains the idle-node process effect only if SEQ_1proc FPR in samenode and in onecore is at least 10 points lower than in unpinned. Otherwise the process effect is reported as present under controlled placement.
(N2) The persistent-process failure is attributed to placement only if INT1r_1proc FPR in samenode and onecore is at most 8%. Otherwise it is reported as present under controlled placement.
(N3) Positive control: crossnode raises FPR above samenode by at least 10 points for at least one design (K5 expected). If not, cross-socket placement is reported as not producing a detectable offset in this harness.
(N4) Sanity: the unpinned condition reproduces B1i exclusive within 10 points (SEQ_1proc 40.6, SEQ_nproc 5.6, INT1r 4.4, INT1r_1proc 22.5); if not, run-to-run variation is reported.
Not met => boundary of the claim; failure is not described as impossibility. Results go below this line; this section is not edited after data collection.

## Results (2026-12-15; analyze_b1n.py; 40 rounds, 0 invalid rows; exclusive cpu03, load1 1-8)
Pooled A/A FPR (MWU; INT1r* also paired in b1n_analysis.txt): SEQ_1proc unpinned 36.9, samenode 30.0, onecore 35.6, crossnode 48.1; SEQ_nproc 14.4, 12.5, 18.1, 40.0; INT1r 3.8, 3.8, 0.6, 24.4; INT1r_1proc 25.6, 20.6, 15.6, 27.5 (K5: 75, 65, 50, 82).
(N1) NOT met: SEQ_1proc samenode is 6.9 pts lower than unpinned [-1.9,+15.6] and onecore 1.3 lower; the process effect persists under controlled placement (K5 80% in both).
(N2) NOT met: INT1r_1proc 20.6 (samenode) and 15.6 (onecore), both > 8%.
(N3) met: crossnode minus samenode +18.1 (SEQ_1proc), +27.5 (SEQ_nproc), +20.6 (INT1r), +6.9 (INT1r_1proc); cross-socket placement produces a detectable offset in this harness.
(N4) met: unpinned within 10 points of B1i exclusive for all four designs (36.9 vs 40.6, 14.4 vs 5.6 [8.8], 3.8 vs 4.4, 25.6 vs 22.5).
Reading: the idle-node process effect and the persistent-process failure are not explained by socket placement; a deliberate cross-socket placement does add an offset, which the unpinned runs do not show (INT1r stays at 3.8% unpinned).
