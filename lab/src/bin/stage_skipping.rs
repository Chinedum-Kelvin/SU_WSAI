//! cargo run --release -p wsai_lab --bin stage_skipping
//! Runs the pre-registered main test, the null control and the sweep; writes lab/results/.
use std::fmt::Write as _;
use std::path::PathBuf;
use wsai_lab::{experiment, Params, Summary};

fn line(name: &str, s: &Summary) -> String {
    format!(
        "| {name} | {:?} | {} | {} | {} | {} | {} |",
        s.verdict,
        s.a_identity_higher,
        s.b_identity_higher,
        s.b_residue_higher,
        s.a_collapsed,
        s.b_collapsed
    )
}

fn main() {
    let out = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("results");
    std::fs::create_dir_all(&out).unwrap();
    let main_p = Params::preregistered();
    let main = experiment(&main_p, 1..=100);
    let null = experiment(&Params { k: 0.0, ..main_p }, 1..=100);

    let mut csv = String::from("seed,mu_end_A,mu_end_B,mean_residue_A,mean_residue_B,collapse_tick_A,collapse_tick_B,transitions_A,transitions_B\n");
    for (s, a, b) in &main.rows {
        let c = |o: Option<usize>| o.map(|t| t.to_string()).unwrap_or_default();
        writeln!(
            csv,
            "{s},{:.6},{:.6},{:.6},{:.6},{},{},{},{}",
            a.mu_end,
            b.mu_end,
            a.mean_residue,
            b.mean_residue,
            c(a.collapse_tick),
            c(b.collapse_tick),
            a.transitions,
            b.transitions
        )
        .unwrap();
    }
    std::fs::write(out.join("main_run_per_seed.csv"), csv).unwrap();

    let mut sweep = String::from("k,theta_B,A_identity_higher,B_identity_higher,B_residue_higher,A_collapsed,B_collapsed,verdict\n");
    for k in [0.0, 0.05, 0.1, 0.2, 0.4, 0.8] {
        for th in [0.3, 0.5, 0.7] {
            let s = experiment(
                &Params {
                    k,
                    theta_b: th,
                    ..main_p
                },
                1..=100,
            );
            writeln!(
                sweep,
                "{k},{th},{},{},{},{},{},{:?}",
                s.a_identity_higher,
                s.b_identity_higher,
                s.b_residue_higher,
                s.a_collapsed,
                s.b_collapsed,
                s.verdict
            )
            .unwrap();
        }
    }
    std::fs::write(out.join("sweep.csv"), &sweep).unwrap();

    let mean = |f: &dyn Fn(&(u64, wsai_lab::Outcome, wsai_lab::Outcome)) -> f64| {
        main.rows.iter().map(f).sum::<f64>() / main.rows.len() as f64
    };
    let mut md = String::new();
    writeln!(md, "| Run | Verdict | A identity higher | B identity higher | B residue higher | A collapsed | B collapsed |").unwrap();
    writeln!(md, "| --- | --- | --- | --- | --- | --- | --- |").unwrap();
    writeln!(md, "{}", line("Main (k = 0.2, θ_B = 0.5)", &main)).unwrap();
    writeln!(md, "{}", line("Null control (k = 0)", &null)).unwrap();
    writeln!(md).unwrap();
    writeln!(md, "Main run means over 100 seeds: μ_A(T) = {:.3}, μ_B(T) = {:.3}; mean residue A = {:.3}, B = {:.3}; transitions A = {:.1}, B = {:.1}.",
        mean(&|r| r.1.mu_end), mean(&|r| r.2.mu_end), mean(&|r| r.1.mean_residue), mean(&|r| r.2.mean_residue),
        mean(&|r| r.1.transitions as f64), mean(&|r| r.2.transitions as f64)).unwrap();
    std::fs::write(out.join("summary.md"), &md).unwrap();
    print!("{md}\n{sweep}");
}
