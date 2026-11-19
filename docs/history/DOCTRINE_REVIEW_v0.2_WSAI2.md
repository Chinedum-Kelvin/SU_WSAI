# Doctrine review: kernel v0.1 → v0.2

The freeze notice says kernel changes need doctrine review and test updates, and that feature expansion belongs outside the kernel. This file is that review. Every kernel change below fixes a defect or closes a gap in an existing doctrine; none adds a feature. New features (the three centrals and the stage-skipping lab) live in their own crates beside the kernel.

**Interfaces.** All public types, fields and function signatures from v0.1 are unchanged. The only additions are guard functions in `doctrine_guard`, a `Node::last_tick()` getter, and one new observable key (`rejected_perturbations`) that appears only when input was refused.

**State of the repository before this review.** On GitHub, `main` holds only the README. The `kernel/` and `config/` folders were never committed, and the kernel did not compile (see change 1). The first commit on this branch imports v0.1 exactly as found, so every change below can be read as a diff.

## Changes

| # | Gap in v0.1 | Doctrine it touches | What v0.2 does | Test |
| --- | --- | --- | --- | --- |
| 1 | `Locality` derived `Eq` and `Hash` over `f64` coordinates, which Rust does not allow. The crate did not build. | Interfaces stable | Kept `Eq` and `Hash` on the public type with hand-written implementations that compare the exact bits of each coordinate, so they always agree. Non-finite coordinates are refused when a node is built. | `locality_eq_and_hash_agree`, `node_with_non_finite_coordinates_is_refused` |
| 2 | Perturbations were summed in arrival order. Floating-point addition is not associative, so with three or more inputs two nodes given the same inputs could disagree. The existing test used only two inputs, where order cannot matter. | "No global authority"; the concurrency-invariance test | Perturbations are put in one canonical order (field, source, timestamp, value) before they are applied. | `order_invariance_with_many_perturbations`. It fails on v0.1 behaviour and passes on v0.2; this was checked by disabling the fix. |
| 3 | A NaN or infinite perturbation went straight into a field. The expression guard then panicked, so one bad input could crash the node. | "All external inputs are perturbations" | External input is now checked and refused, never trusted. A perturbation is refused if it is not finite, is addressed to another locality, targets a field the node lacks, or is larger than the field's span. Refused inputs are counted in the `rejected_perturbations` observable. | `non_finite_perturbation_is_rejected_not_fatal`, `perturbation_for_other_locality_is_rejected`, `unbounded_perturbation_is_rejected` |
| 4 | Residue was hard-coded to `0.0`, so `residue_max` in the config never applied. | Condensation predicate | Residue is now the mean unresolved uncertainty of the tick's accepted input. See decision D2. | `residue_blocks_condensation_until_resolved` |
| 5 | A tick could be run twice or out of order, so the same history could condense μ twice, or move `last_condensation_tick` backwards. | μ monotonic; μ changes only by condensation | A node refuses a tick that does not advance (doctrine violation). | `repeated_tick_is_a_doctrine_violation` |
| 6 | A negative threshold in the config file caused a panic. A misspelt key was silently ignored. | Thresholds finite and non-negative | A config file is external input, so a bad value or an unknown key now returns an error the caller can handle. The panicking guard is kept for internal use. | `negative_threshold_in_config_is_an_error`, `unknown_key_in_config_is_an_error`, `shipped_config_loads` |
| 7 | The expression guard did not check `residual_uncertainty`. | Expressions finite | Now checked. | `expression_with_non_finite_uncertainty_is_rejected` |

The crate version moves from 0.1.0 to 0.2.0. It sets `rust-version = "1.82"`. With the 6 original tests and the 12 new ones, all 18 pass, and `cargo clippy` gives no warnings.

## Decisions for you

These are doctrine questions. The code took the reading noted in each; change it if your doctrine says otherwise.

- **D1. A perturbation on a field with more than one dimension.** v0.1 put the magnitude only on component 0, because `vec![p.magnitude]` has length 1 and the integrator ignores missing components. v0.2 keeps that behaviour exactly. The alternative is to spread the magnitude across every component. All fields in your tests have one dimension, so nothing differs today.
- **D2. What residue is.** The kernel tracks only one unresolved quantity: the uncertainty carried by incoming perturbations. v0.2 uses its mean as residue. Your notes describe transitions as places "for removal of residue" (N126). If residue should instead build up over time, or come from the Affective field, change the one line in `node.rs` marked D2.
- **D3. How often condensation can happen.** When the predicate holds, μ condenses on every tick, so density can climb by `delta_mu` each tick. Your notes treat condensation as something that happens at transitions (N126). If it should be rarer, the place for that is a rule outside the kernel that shapes the inputs, or a new threshold such as a minimum gap between condensations. A new threshold would change the config interface, so it is left for you to decide.
- **D4. Coherence scale.** Coherence is the mean absolute value of the Informational field, and `coherence_min = 0.8` assumes it runs from 0 to 1. Nothing enforces that range unless that field's bounds are set to [0, 1].
- **D5. Can identity fall?** The kernel's doctrine says μ never decreases. Your rung-2 experiment asks for a run "with identity allowed to fall", and your thesis predicts that skipping stages *reduces* identity continuity. The kernel, as written, cannot represent that loss. So the experiment runs in its own model (`lab/`), and the kernel doctrine stands until you decide. The choices are: keep μ monotonic and track loss elsewhere (for example as residue), or allow μ to fall under a new, guarded rule.
