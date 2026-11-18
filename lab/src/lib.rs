//! Stage-skipping model, exactly as fixed in docs/prereg_stage_skipping.md.
use rand::{rngs::SmallRng, Rng, SeedableRng};

#[derive(Debug, Clone, Copy)]
pub struct Params {
    pub ticks: usize,
    pub g: f64,
    pub sigma: f64,
    pub r_env: f64,
    pub p_shock: f64,
    pub shock_mean: f64,
    pub f0: f64,
    pub rho: f64,
    pub k: f64,
    pub theta_b: f64,
    pub d_stage: f64,
    pub d_subcycle: f64,
    pub d_tier: f64,
}

impl Params {
    /// The main-run values from the pre-registration.
    pub fn preregistered() -> Self {
        Self {
            ticks: 5000,
            g: 0.02,
            sigma: 0.5,
            r_env: 0.001,
            p_shock: 0.02,
            shock_mean: 0.1,
            f0: 0.05,
            rho: 0.5,
            k: 0.2,
            theta_b: 0.5,
            d_stage: 0.01,
            d_subcycle: 0.05,
            d_tier: 0.5,
        }
    }
}

/// When a policy transitions.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Policy {
    /// A: only when the stage is complete (m >= 1).
    Complete,
    /// B: at the given maturity.
    Compress(f64),
}

impl Policy {
    fn threshold(&self) -> f64 {
        match self {
            Policy::Complete => 1.0,
            Policy::Compress(t) => *t,
        }
    }
}

/// The shared world of one seed: the same growth noise and shocks for both policies.
pub struct World {
    pub z: Vec<f64>,
    pub shock: Vec<f64>,
}

impl World {
    pub fn new(seed: u64, p: &Params) -> Self {
        let mut rng = SmallRng::seed_from_u64(seed);
        let mut z = Vec::with_capacity(p.ticks);
        let mut shock = Vec::with_capacity(p.ticks);
        for _ in 0..p.ticks {
            // Box-Muller for a standard normal.
            let u1: f64 = rng.gen_range(f64::MIN_POSITIVE..1.0);
            let u2: f64 = rng.gen::<f64>();
            z.push((-2.0 * u1.ln()).sqrt() * (2.0 * std::f64::consts::PI * u2).cos());
            let hit = rng.gen::<f64>() < p.p_shock;
            let u3: f64 = rng.gen_range(f64::MIN_POSITIVE..1.0);
            shock.push(if hit { -p.shock_mean * u3.ln() } else { 0.0 });
        }
        Self { z, shock }
    }
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Outcome {
    pub mu_end: f64,
    pub mean_residue: f64,
    pub collapse_tick: Option<usize>,
    pub transitions: usize,
}

/// Residue at a transition: part cleared in proportion to maturity, unfinished part added.
pub fn residue_after_transition(r: f64, m: f64, p: &Params) -> f64 {
    r * (1.0 - p.rho * m.min(1.0)) + p.k * (1.0 - m).max(0.0)
}

pub fn run(policy: Policy, world: &World, p: &Params) -> Outcome {
    let (mut mu, mut r, mut m) = (1.0f64, 0.0f64, 0.0f64);
    let mut stages = 0usize;
    let mut residue_sum = 0.0;
    let mut collapse = None;
    for t in 0..p.ticks {
        if collapse.is_none() {
            m = (m + p.g * (1.0 + p.sigma * world.z[t])).max(0.0);
            r += p.r_env;
            mu -= world.shock[t] * (p.f0 + r);
            if m >= policy.threshold() {
                r = residue_after_transition(r, m, p);
                stages += 1;
                mu += p.d_stage;
                if stages % 9 == 0 {
                    mu += p.d_subcycle;
                }
                if stages % 81 == 0 {
                    mu += p.d_tier;
                }
                m = 0.0;
            }
            if mu <= 0.0 {
                collapse = Some(t + 1);
            }
        }
        residue_sum += r;
    }
    Outcome {
        mu_end: mu,
        mean_residue: residue_sum / p.ticks as f64,
        collapse_tick: collapse,
        transitions: stages,
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Verdict {
    Supported,
    Falsified,
    Inconclusive,
}

#[derive(Debug, Clone)]
pub struct Summary {
    pub seeds: usize,
    pub a_identity_higher: usize,
    pub b_identity_higher: usize,
    pub b_residue_higher: usize,
    pub a_collapsed: usize,
    pub b_collapsed: usize,
    pub verdict: Verdict,
    pub rows: Vec<(u64, Outcome, Outcome)>,
}

/// The decision rule from the pre-registration (59 of 100 is p < 0.05, one-sided sign test).
pub fn decide(a_higher: usize, b_higher: usize, b_res_higher: usize, seeds: usize) -> Verdict {
    let need = (seeds * 59).div_ceil(100);
    let b_res_not_higher = seeds - b_res_higher;
    if b_higher >= need || b_res_not_higher >= need {
        Verdict::Falsified
    } else if a_higher >= need && b_res_higher >= need {
        Verdict::Supported
    } else {
        Verdict::Inconclusive
    }
}

pub fn experiment(p: &Params, seeds: std::ops::RangeInclusive<u64>) -> Summary {
    let mut rows = Vec::new();
    for s in seeds {
        let w = World::new(s, p);
        let a = run(Policy::Complete, &w, p);
        let b = run(Policy::Compress(p.theta_b), &w, p);
        rows.push((s, a, b));
    }
    let n = rows.len();
    let a_higher = rows.iter().filter(|(_, a, b)| a.mu_end > b.mu_end).count();
    let b_higher = rows.iter().filter(|(_, a, b)| b.mu_end > a.mu_end).count();
    let b_res = rows
        .iter()
        .filter(|(_, a, b)| b.mean_residue > a.mean_residue)
        .count();
    Summary {
        seeds: n,
        a_identity_higher: a_higher,
        b_identity_higher: b_higher,
        b_residue_higher: b_res,
        a_collapsed: rows
            .iter()
            .filter(|(_, a, _)| a.collapse_tick.is_some())
            .count(),
        b_collapsed: rows
            .iter()
            .filter(|(_, _, b)| b.collapse_tick.is_some())
            .count(),
        verdict: decide(a_higher, b_higher, b_res, n),
        rows,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn calm() -> Params {
        Params {
            p_shock: 0.0,
            sigma: 0.0,
            ..Params::preregistered()
        }
    }

    #[test]
    fn complete_policy_transitions_only_at_full_maturity() {
        let p = Params {
            ticks: 49,
            ..calm()
        };
        let w = World::new(1, &p);
        assert_eq!(run(Policy::Complete, &w, &p).transitions, 0);
        let p = Params {
            ticks: 50,
            ..calm()
        };
        let w = World::new(1, &p);
        assert_eq!(run(Policy::Complete, &w, &p).transitions, 1);
    }

    #[test]
    fn compress_policy_transitions_at_its_threshold() {
        let p = Params {
            ticks: 25,
            ..calm()
        };
        let w = World::new(1, &p);
        assert_eq!(run(Policy::Compress(0.5), &w, &p).transitions, 1);
    }

    #[test]
    fn residue_rule_matches_the_preregistration() {
        let p = Params::preregistered();
        assert!((residue_after_transition(0.4, 1.0, &p) - 0.2).abs() < 1e-12);
        assert!((residue_after_transition(0.4, 0.5, &p) - (0.4 * 0.75 + 0.2 * 0.5)).abs() < 1e-12);
    }

    #[test]
    fn same_threshold_means_same_life() {
        let p = Params::preregistered();
        let w = World::new(3, &p);
        assert_eq!(
            run(Policy::Complete, &w, &p),
            run(Policy::Compress(1.0), &w, &p)
        );
    }

    #[test]
    fn collapse_is_permanent() {
        let p = Params {
            p_shock: 1.0,
            shock_mean: 5.0,
            ..Params::preregistered()
        };
        let w = World::new(4, &p);
        let o = run(Policy::Complete, &w, &p);
        assert!(o.collapse_tick.is_some());
        assert!(o.mu_end <= 0.0);
        assert!(o.transitions < 5);
    }

    #[test]
    fn identity_can_fall() {
        let p = Params {
            ticks: 40,
            p_shock: 1.0,
            ..calm()
        };
        let w = World::new(5, &p);
        assert!(run(Policy::Complete, &w, &p).mu_end < 1.0);
    }

    #[test]
    fn decision_rule() {
        assert_eq!(decide(59, 41, 59, 100), Verdict::Supported);
        assert_eq!(decide(58, 42, 99, 100), Verdict::Inconclusive);
        assert_eq!(decide(30, 59, 99, 100), Verdict::Falsified);
        assert_eq!(decide(90, 10, 41, 100), Verdict::Falsified);
    }
}
