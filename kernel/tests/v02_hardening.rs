//! Tests added in v0.2. Each one names the gap it closes; see DOCTRINE_REVIEW_v0.2.md.
use std::collections::HashSet;
use std::path::PathBuf;

use tokio::sync::mpsc;
use uuid::Uuid;

use wsai_kernel::agency::Agency;
use wsai_kernel::condensation::load_thresholds;
use wsai_kernel::doctrine_guard;
use wsai_kernel::expression::Expression;
use wsai_kernel::field::FieldIntegrator;
use wsai_kernel::node::Node;
use wsai_kernel::perturbation::Perturbation;
use wsai_kernel::types::{FieldTarget, Locality, MuCell, ParameterIsland, Seed, Tick};

fn here() -> Locality {
    Locality {
        region: "test".to_string(),
        coordinates: None,
    }
}

fn field(name: FieldTarget, v: f64) -> FieldIntegrator {
    FieldIntegrator {
        name,
        value: vec![v],
        lower: -1.0,
        upper: 1.0,
        decay: 0.0,
        noise_scale: 0.0,
    }
}

fn thresholds_file(contents: &str) -> PathBuf {
    let path = std::env::temp_dir().join(format!("cond_{}.toml", Uuid::new_v4()));
    std::fs::write(&path, contents).unwrap();
    path
}

const GOOD: &str = "coherence_min = 0.8\nresidue_max = 0.1\nenergy_min = 0.2\ndelta_mu = 0.01\n";

fn node_with(
    fields: Vec<FieldIntegrator>,
) -> (Node, mpsc::Sender<Perturbation>, mpsc::Receiver<Expression>) {
    let (ptx, prx) = mpsc::channel(64);
    let (etx, erx) = mpsc::channel(64);
    let node = Node::new(
        here(),
        MuCell::new(Uuid::from_u128(1), 0.0, 0),
        ParameterIsland {
            id: Uuid::from_u128(2),
            version: 0,
            payload: serde_json::json!({}),
        },
        fields,
        Vec::<Box<dyn Agency>>::new(),
        prx,
        etx,
        Seed(42),
        load_thresholds(thresholds_file(GOOD)).unwrap(),
    );
    (node, ptx, erx)
}

fn pert(
    src: u128,
    magnitude: f64,
    uncertainty: f64,
    locality: Locality,
    field: FieldTarget,
) -> Perturbation {
    Perturbation {
        source: Uuid::from_u128(src),
        timestamp: Tick(1),
        magnitude,
        locality,
        uncertainty,
        field,
    }
}

/// v0.1 did not compile: `Locality` derived `Eq` and `Hash` over `f64`.
#[test]
fn locality_eq_and_hash_agree() {
    let a = Locality {
        region: "r".into(),
        coordinates: Some([1.0, 2.0, 3.0]),
    };
    let b = a.clone();
    let c = Locality {
        region: "r".into(),
        coordinates: Some([1.0, 2.0, 3.5]),
    };
    let set: HashSet<Locality> = [a.clone(), b, c].into_iter().collect();
    assert_eq!(set.len(), 2);
    assert!(set.contains(&a));
}

/// v0.1 summed perturbations in arrival order. With three or more, floating-point
/// rounding made two nodes with the same inputs disagree. (0.1+0.2)+0.3 != 0.1+(0.2+0.3).
#[tokio::test]
async fn order_invariance_with_many_perturbations() {
    let mags = [0.1, 0.2, 0.3];
    let mut forward = Vec::new();
    for (i, m) in mags.iter().enumerate() {
        forward.push(pert(
            100 + i as u128,
            *m,
            0.01,
            here(),
            FieldTarget::Energetic,
        ));
    }
    let mut backward = forward.clone();
    backward.reverse();

    let (mut a, atx, mut arx) = node_with(vec![field(FieldTarget::Energetic, 0.0)]);
    let (mut b, btx, mut brx) = node_with(vec![field(FieldTarget::Energetic, 0.0)]);
    for p in forward {
        atx.send(p).await.unwrap();
    }
    for p in backward {
        btx.send(p).await.unwrap();
    }
    a.tick(Tick(1)).await;
    b.tick(Tick(1)).await;
    let ea = arx.recv().await.unwrap();
    let eb = brx.recv().await.unwrap();
    assert_eq!(ea, eb);
    assert_eq!(
        a.fields[0].value[0].to_bits(),
        b.fields[0].value[0].to_bits()
    );
}

/// v0.1: a NaN perturbation reached the field, then `assert_expression` panicked.
/// External input could crash the node.
#[tokio::test]
async fn non_finite_perturbation_is_rejected_not_fatal() {
    let (mut n, tx, mut rx) = node_with(vec![field(FieldTarget::Energetic, 0.0)]);
    tx.send(pert(1, f64::NAN, 0.0, here(), FieldTarget::Energetic))
        .await
        .unwrap();
    tx.send(pert(2, 0.25, f64::INFINITY, here(), FieldTarget::Energetic))
        .await
        .unwrap();
    n.tick(Tick(1)).await;
    let e = rx.recv().await.unwrap();
    assert_eq!(n.fields[0].value[0], 0.0);
    let r = e
        .observables
        .iter()
        .find(|o| o.key == "rejected_perturbations")
        .unwrap();
    assert_eq!(r.value, 2.0);
}

/// v0.1 applied perturbations addressed to any locality. A node is local.
#[tokio::test]
async fn perturbation_for_other_locality_is_rejected() {
    let (mut n, tx, _rx) = node_with(vec![field(FieldTarget::Energetic, 0.0)]);
    let elsewhere = Locality {
        region: "elsewhere".into(),
        coordinates: None,
    };
    tx.send(pert(1, 0.5, 0.0, elsewhere, FieldTarget::Energetic))
        .await
        .unwrap();
    n.tick(Tick(1)).await;
    assert_eq!(n.fields[0].value[0], 0.0);
}

/// Unbounded perturbations were checked for agencies but not for external input.
#[test]
fn unbounded_perturbation_is_rejected() {
    let f = vec![field(FieldTarget::Energetic, 0.0)];
    let p = pert(1, 5.0, 0.0, here(), FieldTarget::Energetic);
    assert_eq!(
        doctrine_guard::check_perturbation(&p, &here(), &f),
        Err(doctrine_guard::PerturbationRejection::Unbounded)
    );
}

/// v0.1 let the same tick run twice, so the same history could condense twice.
#[tokio::test]
#[should_panic(expected = "tick did not advance")]
async fn repeated_tick_is_a_doctrine_violation() {
    let (mut n, _tx, _rx) = node_with(vec![field(FieldTarget::Energetic, 0.0)]);
    n.tick(Tick(5)).await;
    n.tick(Tick(5)).await;
}

/// v0.1 panicked on a negative threshold in the config file; it is external input,
/// so it now returns an error the caller can handle.
#[test]
fn negative_threshold_in_config_is_an_error() {
    let p = thresholds_file(
        "coherence_min = -0.8\nresidue_max = 0.1\nenergy_min = 0.2\ndelta_mu = 0.01\n",
    );
    assert!(load_thresholds(p).is_err());
}

/// A misspelt key was silently ignored in v0.1.
#[test]
fn unknown_key_in_config_is_an_error() {
    let p = thresholds_file(&format!("{GOOD}coherence_minn = 0.9\n"));
    assert!(load_thresholds(p).is_err());
}

/// v0.1 hard-coded residue to 0.0, so `residue_max` never applied.
#[tokio::test]
async fn residue_blocks_condensation_until_resolved() {
    let fields = vec![
        field(FieldTarget::Energetic, 0.5),
        field(FieldTarget::Informational, 0.9),
    ];
    let (mut n, tx, _rx) = node_with(fields);
    tx.send(pert(1, 0.0, 0.5, here(), FieldTarget::Energetic))
        .await
        .unwrap();
    n.tick(Tick(1)).await;
    assert_eq!(
        n.mu.density(),
        0.0,
        "uncertain input must not condense identity"
    );
    n.tick(Tick(2)).await;
    assert!(
        (n.mu.density() - 0.01).abs() < 1e-12,
        "clear tick condenses by delta_mu"
    );
    assert_eq!(n.mu.last_condensation_tick(), 2);
    assert_eq!(n.island.version, 1);
}

#[test]
#[should_panic(expected = "residual uncertainty")]
fn expression_with_non_finite_uncertainty_is_rejected() {
    let e = Expression {
        timestamp: Tick(1),
        affected: vec![here()],
        observables: vec![],
        residual_uncertainty: f64::NAN,
    };
    doctrine_guard::assert_expression(&e);
}

/// The shipped config file must load.
#[test]
fn shipped_config_loads() {
    let p = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../config/condensation.toml");
    let t = load_thresholds(p).expect("config/condensation.toml");
    assert_eq!(t.delta_mu(), 0.01);
}

#[test]
#[should_panic(expected = "locality invalid")]
fn node_with_non_finite_coordinates_is_refused() {
    let (_ptx, prx) = mpsc::channel(1);
    let (etx, _erx) = mpsc::channel(1);
    let _ = Node::new(
        Locality {
            region: "r".into(),
            coordinates: Some([f64::NAN, 0.0, 0.0]),
        },
        MuCell::new(Uuid::from_u128(1), 0.0, 0),
        ParameterIsland {
            id: Uuid::from_u128(2),
            version: 0,
            payload: serde_json::json!({}),
        },
        vec![field(FieldTarget::Energetic, 0.0)],
        Vec::<Box<dyn Agency>>::new(),
        prx,
        etx,
        Seed(1),
        load_thresholds(thresholds_file(GOOD)).unwrap(),
    );
}
