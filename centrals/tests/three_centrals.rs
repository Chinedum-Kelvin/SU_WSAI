//! Tests of the rules in docs/three_central_design.md.
use wsai_centrals::{Config, Method, Proposal, Realm, RestructureOutcome};

fn trained(seed: u64, episodes: u64) -> Realm {
    let mut r = Realm::new(Config::default(), seed);
    for _ in 0..episodes {
        r.episode(true);
    }
    r
}

fn mean_abs_error(r: &mut Realm, episodes: u64) -> f64 {
    (0..episodes)
        .map(|_| r.episode(true).error.abs())
        .sum::<f64>()
        / episodes as f64
}

/// Rule 1: centres improve on themselves; cohesion and supply rise with them.
#[test]
fn centres_learn_and_cohesion_rises() {
    let mut r = Realm::new(Config::default(), 1);
    let early = mean_abs_error(&mut r, 50);
    for _ in 0..1000 {
        r.episode(true);
    }
    let late = mean_abs_error(&mut r, 50);
    assert!(late < early / 10.0, "early {early}, late {late}");
    assert!(r.tertiary().cohesion() > 0.9);
}

/// Rule 2: every record reaches every other centre's dead space.
#[test]
fn business_secrets_reach_every_centre() {
    let mut r = Realm::new(Config::default(), 2);
    r.episode(true);
    let n = r.cfg.n_steps;
    for c in r.centres() {
        assert_eq!(
            c.hibernated_len(),
            n - 1,
            "each centre keeps the other centres' records"
        );
    }
    assert_eq!(
        r.primary().catalogue().len(),
        n,
        "the central keeps all of them"
    );
}

/// Rule 3: conscious memory is bounded; the catalogue is not.
#[test]
fn conscious_memory_is_bounded() {
    let r = trained(3, 10);
    assert_eq!(r.primary().conscious().count(), r.cfg.conscious_capacity);
    assert_eq!(r.primary().catalogue().len(), 10 * r.cfg.n_steps);
}

/// Rule 4: a task that does not need the central leaves it untouched, but it still hears.
#[test]
fn task_without_central_still_reports_to_it() {
    let mut r = trained(4, 20);
    let (corr, coh, cat) = (
        r.primary().correction(),
        r.tertiary().cohesion(),
        r.primary().catalogue().len(),
    );
    let rep = r.episode(false);
    assert!(!rep.used_central);
    assert_eq!(r.primary().correction(), corr);
    assert_eq!(r.tertiary().cohesion(), coh);
    assert_eq!(r.primary().catalogue().len(), cat + r.cfg.n_steps);
}

/// Rules 5 and 8: the audit finds an impaired centre, discloses fully, the centres vote,
/// the swap is applied, and the mother role restores both steps from hibernated records.
#[test]
fn audit_vote_and_nurture_recover_an_impaired_centre() {
    let mut r = trained(5, 1500);
    let healthy = mean_abs_error(&mut r, 50);
    r.impair(3, Method { a: -1.0, b: 0.8 });
    for _ in 0..30 {
        r.episode(true);
    }
    let before = r.assignments().to_vec();
    let outcome = r.restructure_from_audit().expect("audit should propose");
    let RestructureOutcome::Voted(v) = outcome else {
        panic!("{outcome:?}")
    };
    assert!(v.passed, "{v:?}");
    assert_eq!(
        v.yes + v.no,
        r.cfg.n_steps,
        "only specialised centres vote; the central has no ballot"
    );
    assert_ne!(r.assignments(), &before[..]);
    for _ in 0..200 {
        r.episode(true);
    }
    let after = mean_abs_error(&mut r, 50);
    assert!(
        after < healthy * 10.0 + 1e-3,
        "healthy {healthy}, after {after}"
    );
}

/// Rule 5: the centres refuse to undo a good restructuring, even though the central proposes it.
#[test]
fn majority_can_refuse_the_central() {
    let mut r = trained(5, 1500);
    r.impair(3, Method { a: -1.0, b: 0.8 });
    for _ in 0..30 {
        r.episode(true);
    }
    let Some(RestructureOutcome::Voted(v)) = r.restructure_from_audit() else {
        panic!()
    };
    assert!(v.passed);
    for _ in 0..200 {
        r.episode(true);
    }
    // Now the central proposes putting centre 3 back on the step it failed at.
    let held_by_3 = r.assignments().iter().position(|&c| c == 3).unwrap();
    let p = Proposal::Swap {
        step_a: held_by_3,
        step_b: 3,
    };
    let before = r.assignments().to_vec();
    let d = r.disclose(p);
    let RestructureOutcome::Voted(v) = r.restructure(&d) else {
        panic!()
    };
    assert!(!v.passed, "{v:?}");
    assert_eq!(
        r.assignments(),
        &before[..],
        "a refused proposal changes nothing"
    );
}

/// Rule 6: the central cannot withhold evidence.
#[test]
fn incomplete_disclosure_is_refused_before_the_vote() {
    let mut r = trained(6, 100);
    let p = Proposal::Swap {
        step_a: 0,
        step_b: 1,
    };
    let mut d = r.disclose(p);
    d.records.pop();
    let before = r.assignments().to_vec();
    assert_eq!(
        r.restructure(&d),
        RestructureOutcome::RefusedIncompleteDisclosure
    );
    assert_eq!(r.assignments(), &before[..]);
}

/// The central cannot invent evidence either.
#[test]
fn fabricated_evidence_is_refused() {
    let mut r = trained(6, 100);
    let mut d = r.disclose(Proposal::Swap {
        step_a: 0,
        step_b: 1,
    });
    let mut fake = d.records[0].clone();
    fake.error = 99.0;
    d.records.push(fake);
    assert_eq!(
        r.restructure(&d),
        RestructureOutcome::RefusedUnfoundedDisclosure
    );
}

#[test]
fn invalid_proposal_is_refused() {
    let mut r = trained(6, 10);
    let d = r.disclose(Proposal::Swap {
        step_a: 2,
        step_b: 2,
    });
    assert_eq!(r.restructure(&d), RestructureOutcome::RefusedInvalid);
}

/// Rule 9: the 3° central is a fixed formula: total = budget × cohesion, split by demand.
#[test]
fn tertiary_supply_follows_cohesion_and_demand() {
    let r = Realm::new(Config::default(), 7);
    let t = r.tertiary();
    let s = t.supply(12.0, 1.0, 11.0);
    let total = 12.0 * t.cohesion();
    assert!((s.primary + s.secondary - total).abs() < 1e-12);
    assert!((s.primary - total / 12.0).abs() < 1e-12);
    assert!((s.held_back - (12.0 - total)).abs() < 1e-12);
}

/// The 2° central's framework weights sum to one.
#[test]
fn secondary_weights_are_a_distribution() {
    let r = trained(8, 50);
    let w = r.secondary().weights(r.centres());
    assert!((w.iter().sum::<f64>() - 1.0).abs() < 1e-12);
    assert!(w.iter().all(|x| *x > 0.0));
}

/// Same seed, same history.
#[test]
fn realm_is_deterministic() {
    let mut a = Realm::new(Config::default(), 9);
    let mut b = Realm::new(Config::default(), 9);
    for _ in 0..200 {
        assert_eq!(a.episode(true), b.episode(true));
    }
}
