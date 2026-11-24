# Doctrine note: v0.8, 24 November 2026 (no kernel change)

The kernel is unchanged in v0.8. What changed is that the SU now uses it: every being's identity moves only through `wsai.kernel.condensation.try_condense`, with the doctrine guard's `assert_mu_monotonic` on every condensation (`wsai/life/whole.py`). The life engine's own line that raised μ was removed. `tests/test_su_v08.py::test_mu_moves_only_through_the_kernel` proves every condensation in a world went through the kernel, and that the mirror kept for speed always equals the kernel cell.

---

# Doctrine review: kernel v0.5, 22 November 2026

The owner decided three of the kernel's open points on 22 November 2026 (SU Specification, "Your decisions"). The freeze notice requires a doctrine review and test updates for a kernel change; this section is that review. The v0.3 review follows it unchanged.

| Owner's decision, in his words | Rule in v0.5 | Test (`tests/test_kernel.py`) |
| --- | --- | --- |
| K3, how often condensation happens: "as often as the entity transitions" | `Node.tick(t, transition=True)` marks a transition. Condensation is tried only then, never between. The Whole Self marks a transition when the mind crosses. | `test_no_condensation_between_transitions` |
| K2, what residue is: "the toxins that are found on or buried deep in the entity following every refinement they undergo, because they might not be following the perfect path, process, provisions that exists uniquely for them" | Residue builds up over the stage since the last transition (the mean uncertainty of what the node took in). After every transition a share of it (`residue_carry`, 0.5) stays buried and counts at the next. | `test_residue_blocks_condensation_until_resolved`, `test_residue_is_the_mean_over_the_stage` |
| K5, whether condensation spends energy: "yes, it spends energy in the process but at the end there is a quantitative/qualitative change in the entity's capacity and capability of/for energy which compensates" | A condensation spends `energy_cost` (0.05) from the energetic field, reported as the observable `condensation_heat`, and raises that field's upper bound by `capacity_gain` (0.06). | `test_condensation_spends_energy_and_raises_capacity`, `test_no_condensation_no_cost` |
| K4, whether μ can fall: "not yet decided yet, just keep working with what we have on ground" | Unchanged: μ never falls. | `test_mu_never_falls_over_a_long_noisy_run` |

**Config.** `config/condensation.toml` gains three keys: `energy_cost`, `capacity_gain`, `residue_carry`. Each is optional and defaults to 0, so a v0.4 config still loads and behaves as before except for K3. A negative or non-finite value, or `residue_carry` above 1, is an error the caller handles (`test_v05_config_keys`).

**The Whole Self.** Its report is unchanged: the body already condensed only at the steps where the mind crossed, and the residue it received was 0 at those steps.

**Still open.** K1 (a perturbation moves only the first component of a field) was not answered and is unchanged.

---

# Doctrine review: kernel v0.3 (Python), 18 November 2026

**v0.4 note (19 November 2026):** the kernel is unchanged in v0.4. The emergence world (`wsai/life`) and `explore` are feature expansion outside the kernel, so no review is needed. The emergence world has its own energy law, checked every tick, and its own identity that can fall (an entity dies). Decision 4 below is still yours.

The freeze notice says kernel interface changes need a doctrine review and test updates, and that feature expansion belongs outside the kernel. This file is that review for the move to Python and the merge of the two v0.2 kernels. The two earlier reviews are kept in `docs/history/`.

## What changed in the kernel

**Nothing in the doctrine.** v0.3 is a port, plus the union of the fixes both v0.2 reviews made separately:

| Doctrine | Rule in v0.3 | From | Test (`tests/test_kernel.py`) |
| --- | --- | --- | --- |
| All external inputs are perturbations | A perturbation is refused if it is not finite, has negative uncertainty, is addressed to another locality, targets a missing field, or is larger than the field's span. A refusal is counted in the `rejected_perturbations` observable. It never stops the node. | both (counting from WSAI 2, negative uncertainty from WSAI 3) | `test_bad_perturbation_is_refused_and_counted_never_fatal` (7 cases) |
| No global authority; concurrency invariance | Inputs are summed in one canonical order | both | `test_order_of_arrival_never_changes_the_expression` |
| μ changes only by condensation; μ never falls | Checked before and after every tick; a tick must advance | both; tick order from WSAI 2 | `test_mu_mutation_outside_condensation_fails`, `test_repeated_or_rewound_tick_is_a_doctrine_violation`, `test_mu_never_falls_over_a_long_noisy_run` |
| The condensation predicate | Residue is the mean uncertainty of the tick's accepted input | both | `test_residue_blocks_condensation_until_resolved` |
| Thresholds finite and not negative | A bad config file is an error the caller handles; an unknown or missing key is an error | WSAI 2 | `test_config_errors_are_errors_not_crashes`, `test_shipped_config_loads` |
| Expressions finite | Values and residual uncertainty checked | WSAI 2 | `test_expression_with_non_finite_*` |

**Interfaces.** Every public type and function of the Rust kernel has a Python counterpart with the same name and fields. There are two differences, and both come from the language. (1) The Rust node reads input from a channel and sends its expression on another. The Python node has `send(perturbation)`, and `tick(t)` returns the expression. (2) A Rust panic is a `DoctrineViolation` exception.

**Randomness.** Field noise uses the kernel's own FNV seed derivation, unchanged. The generator behind it is Python's, so the noise values differ from Rust's, but each run is still fully determined by its seed. The Whole Self uses no field noise, which is why it reproduces the Rust run exactly.

## Outside the kernel (no review needed, listed for completeness)

- `wsai.mind`: a port of WSAI 3's knowledge crate. Its behaviour is unchanged and checked against the Rust reports. One hook is new: `Mind.link_suggester`. It is off unless you pass `--learned-links`. A suggestion is only a proposal from the nervous centre, so it still passes all six invariants of C.
- `wsai.learn.centrals`: a port of WSAI 2's centrals, with centres as PyTorch modules. Each governance rule has a ported test. One test is new: `test_no_energy_no_learning`.
- `wsai.learn.lab`: a port of the pre-registered experiment, vectorised. A test checks it against a plain loop to 1e-9.
- `wsai.learn.encoder` and `wsai.ask`: new. They read the corpus and suggest; they cannot write to the mind.
- `wsai.data`: new. The crawler and the data chain. Training reads only registered records. Web text enters at tier 3, so the mind's C (Scripture first, status discipline) keeps it below your words.

## Decisions still open for you

These were left open by one or both earlier reviews. v0.3 keeps the reading noted under each.

1. **Perturbation shape (D1 in both).** A perturbation moves only the first component of a field. All fields in use have one component, so nothing depends on this yet.
2. **What residue is (WSAI 2, D2).** Today residue is the uncertainty of this tick's input. Your notes call transitions places "for removal of residue" (N126), which suggests residue might build up over time instead.
3. **How often condensation happens (WSAI 2, D3; WSAI 3, item 3).** At most once per tick, whenever the predicate holds.
4. **Can identity fall? (WSAI 2, D5).** The kernel's μ never falls. The mind's measured μ can fall, and the lab's identity can fall and collapse. This split is how the Whole Self keeps "μ only rises, through condensation" exact. If you decide μ itself may fall, that is a kernel change and needs its own review.
5. **Should condensation spend energy in the body (WSAI 3, item 2)?** Today energy is conserved in the mind's ledger, not in the body.
