# Stage-skipping experiment: PyTorch replication

Model, parameters and decision rule as pre-registered (docs/prereg_stage_skipping.md). 100 seeds, fresh random worlds from PyTorch's generator, so the counts are a replication, not a copy, of the Rust run.

| Run | Verdict | A identity higher | B identity higher | B residue higher | A collapsed | B collapsed |
| --- | --- | --- | --- | --- | --- | --- |
| Main (k = 0.2, theta_B = 0.5) | Supported | 100 | 0 | 100 | 0 | 73 |
| Null control (k = 0) | Falsified | 0 | 100 | 100 | 0 | 0 |
| Strict null (k = 0, clearing independent of maturity) - exploratory | Falsified | 0 | 100 | 0 | 0 | 0 |

Main run means: mu_A(T) = 1.740, mu_B(T) = 0.119; mean residue A = 0.074, B = 0.459; transitions A = 98.3, B = 126.1.

Rust run for comparison (docs/results_stage_skipping.md): Main Supported 100/0/100, A collapsed 0, B collapsed 68; Null Falsified 0/100/100.

## Sweep (exploratory): seeds out of 100 where A ends higher

| k \ theta_B | 0.3 | 0.5 | 0.7 |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 0 |
| 0.05 | 0 | 0 | 3 |
| 0.1 | 47 | 43 | 99 |
| 0.2 | 100 | 100 | 100 |
| 0.4 | 100 | 100 | 100 |
| 0.8 | 100 | 100 | 100 |

A model result only, not evidence about people or the world.
