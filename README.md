# SU_WSAI
Kernel scaffold and configuration.

Layout:
- kernel/ — the WSAI kernel (v0.2). Frozen interfaces; see the notice below.
- config/condensation.toml — condensation thresholds
- centrals/ — the three-central intelligence system from N145–N147, built on the kernel through its `Agency` trait
- lab/ — pre-registered experiments; first: stage-skipping (rung 2)
- docs/ — specification, pre-registration, results
- DOCTRINE_REVIEW_v0.2.md — every kernel change since v0.1, with the decisions left to you

Kernel Freeze Notice:
Kernel interfaces are considered stable.
Changes require doctrine review and test updates.
Feature expansion belongs outside the kernel.

Run:
- `cargo test --workspace` — all tests (kernel, centrals, lab)
- `cargo run -p wsai_centrals --example run_realm -- 3000 7` — watch a realm learn and restructure
- `cargo run --release -p wsai_lab --bin stage_skipping` — re-run the stage-skipping experiment

Needs Rust 1.82 or newer.
