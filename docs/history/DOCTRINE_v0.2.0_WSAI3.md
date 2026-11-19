# Doctrine review, kernel v0.2.0 (18 November 2026)

The kernel's freeze notice says interface changes need a doctrine review and test updates, and that feature expansion belongs outside the kernel. This file is that review.

**Scope.** Five changes were made inside `kernel/`. Each closes a gap that a new test in `kernel/tests/doctrine_review_v2.rs` shows. Before the fix, each of those tests failed. No public type or function was removed or renamed. One function was added: `doctrine_guard::assert_perturbation`. All new features (the mind, the council, owner actions) live outside the kernel, in `knowledge/` and `wsai/`.

| # | Gap found | Effect before | Change | Test |
| --- | --- | --- | --- | --- |
| D0 | `Locality` derived `Eq` and `Hash` over `f64` coordinates | The kernel did not compile, so the doctrine harness had never run | `PartialEq`, `Eq` and `Hash` implemented by bit pattern. The interface is unchanged and the three traits agree | the original 6 tests now run and pass |
| D1 | Perturbations entered the fields unchecked; only agency deltas were guarded | A NaN magnitude passed `clamp` (which keeps NaN), poisoned the field and crashed the node a tick later. An oversized magnitude was silently clipped | New `assert_perturbation`: the field must exist, the magnitude must be finite and within the field's span, the uncertainty finite and not negative. Same fail-closed rule as agency deltas | `d1_non_finite_perturbation_is_rejected_at_the_door`, `d1_unbounded_perturbation_is_rejected` |
| D2 | Perturbations were summed in arrival order | Floating-point sums depend on order: 0.1 + 0.2 + 0.3 and 0.3 + 0.2 + 0.1 differ. The concurrency-invariance doctrine held only by luck in the original test | Incoming perturbations are put in a canonical order (field, source, time, magnitude, uncertainty) before integration | `d2_order_of_arrival_never_changes_the_expression` |
| D3 | `residue` was hard-coded to `0.0` | The `residue_max` predicate in `condensation.toml` could never block a condensation | Residue is now the mean uncertainty of the tick's accepted perturbations | `d3_residue_blocks_condensation_when_uncertainty_is_high` |
| D4 | A node applied perturbations addressed to any locality | Breaks "local node; no global authority" | A node applies only perturbations whose locality equals its own | `d4_perturbation_for_another_locality_is_not_applied` |

## Left as they were, for your decision

1. **Perturbation shape.** A perturbation adds its magnitude to the first slot of a field only (`vec![p.magnitude]`). Agency deltas must match the field's full shape. For one-dimensional fields, as in the Whole Self, this makes no difference.
2. **Condensation and energy.** The kernel's condensation does not spend energy. Conservation is kept in the mind's ledger instead (`knowledge/src/ledger.rs`). If it should also hold in the body, that is a change to `try_condense` and needs its own review.
3. **One condensation per tick.** If the mind crosses twice in one step, the body condenses once. This is the kernel's design and has not been changed.
4. **Panics.** The guard fails closed by panicking, as before. A running service may want to catch these at the node boundary instead.

## Values

`config/condensation.toml` is unchanged: `coherence_min = 0.8`, `residue_max = 0.1`, `energy_min = 0.2`, `delta_mu = 0.01`. It now governs both layers. The mind keeps `energy_min × total` back as a reserve for crossings.
