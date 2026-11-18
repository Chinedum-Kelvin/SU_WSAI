use std::path::PathBuf;

use tokio::sync::mpsc;
use uuid::Uuid;

use wsai_kernel::agency::Agency;
use wsai_kernel::condensation::load_thresholds;
use wsai_kernel::doctrine_guard;
use wsai_kernel::expression::{Expression, Observable};
use wsai_kernel::field::{FieldDelta, FieldIntegrator};
use wsai_kernel::node::Node;
use wsai_kernel::perturbation::Perturbation;
use wsai_kernel::types::{FieldTarget, Locality, MuCell, ParameterIsland, Seed, Tick};

fn write_thresholds_file(contents: &str) -> PathBuf {
    let path = std::env::temp_dir().join(format!("condensation_{}.toml", Uuid::new_v4()));
    std::fs::write(&path, contents).expect("write thresholds file");
    path
}

fn load_test_thresholds() -> wsai_kernel::condensation::CondensationThresholds {
    let path = write_thresholds_file(
        "coherence_min = 0.8\nresidue_max = 0.1\nenergy_min = 0.2\ndelta_mu = 0.01\n",
    );
    load_thresholds(path).expect("load thresholds")
}

fn build_node() -> (Node, mpsc::Sender<Perturbation>, mpsc::Receiver<Expression>) {
    let (pert_tx, pert_rx) = mpsc::channel(16);
    let (expr_tx, expr_rx) = mpsc::channel(16);

    let fields = vec![FieldIntegrator {
        name: FieldTarget::Energetic,
        value: vec![0.0],
        lower: -1.0,
        upper: 1.0,
        decay: 0.0,
        noise_scale: 0.0,
    }];

    let node = Node::new(
        Locality {
            region: "test".to_string(),
            coordinates: None,
        },
        MuCell::new(Uuid::from_u128(1), 0.0, 0),
        ParameterIsland {
            id: Uuid::from_u128(2),
            version: 0,
            payload: serde_json::json!({}),
        },
        fields,
        Vec::<Box<dyn Agency>>::new(),
        pert_rx,
        expr_tx,
        Seed(42),
        load_test_thresholds(),
    );

    (node, pert_tx, expr_rx)
}

#[tokio::test]
#[should_panic]
async fn mu_mutation_outside_condensation_fails() {
    let (mut node, _pert_tx, _expr_rx) = build_node();
    let new_mu = MuCell::new(
        node.mu.id(),
        node.mu.density() + 0.5,
        node.mu.last_condensation_tick(),
    );
    node.mu = new_mu;
    node.tick(Tick(1)).await;
}

#[test]
#[should_panic]
fn expression_with_non_finite_value_is_rejected() {
    let locality = Locality {
        region: "test".to_string(),
        coordinates: None,
    };
    let expr = Expression {
        timestamp: Tick(1),
        affected: vec![locality.clone()],
        observables: vec![Observable {
            key: "obs".to_string(),
            value: f64::NAN,
            locality,
        }],
        residual_uncertainty: 0.0,
    };
    doctrine_guard::assert_expression(&expr);
}

#[test]
#[should_panic]
fn unbounded_delta_is_rejected() {
    let fields = vec![FieldIntegrator {
        name: FieldTarget::Energetic,
        value: vec![0.0],
        lower: -1.0,
        upper: 1.0,
        decay: 0.0,
        noise_scale: 0.0,
    }];
    let delta = FieldDelta {
        name: FieldTarget::Energetic,
        contribution: vec![10.0],
    };
    doctrine_guard::assert_agency_deltas(&[delta], &fields);
}

#[test]
fn missing_condensation_config_fails() {
    let path = std::env::temp_dir().join(format!("missing_{}.toml", Uuid::new_v4()));
    let res = load_thresholds(path);
    assert!(res.is_err());
}

#[test]
fn malformed_condensation_config_fails() {
    let path = write_thresholds_file("coherence_min = \"bad\"\n");
    let res = load_thresholds(path);
    assert!(res.is_err());
}

#[tokio::test]
async fn concurrency_invariance_reordered_perturbations() {
    let (mut node_a, pert_tx_a, mut expr_rx_a) = build_node();
    let (mut node_b, pert_tx_b, mut expr_rx_b) = build_node();

    let p1 = Perturbation {
        source: Uuid::from_u128(10),
        timestamp: Tick(1),
        magnitude: 0.3,
        locality: Locality {
            region: "test".to_string(),
            coordinates: None,
        },
        uncertainty: 0.1,
        field: FieldTarget::Energetic,
    };
    let p2 = Perturbation {
        source: Uuid::from_u128(11),
        timestamp: Tick(1),
        magnitude: -0.1,
        locality: Locality {
            region: "test".to_string(),
            coordinates: None,
        },
        uncertainty: 0.2,
        field: FieldTarget::Energetic,
    };

    pert_tx_a.send(p1.clone()).await.unwrap();
    pert_tx_a.send(p2.clone()).await.unwrap();

    pert_tx_b.send(p2).await.unwrap();
    pert_tx_b.send(p1).await.unwrap();

    node_a.tick(Tick(1)).await;
    node_b.tick(Tick(1)).await;

    let expr_a = expr_rx_a.recv().await.expect("expression a");
    let expr_b = expr_rx_b.recv().await.expect("expression b");

    assert_eq!(expr_a, expr_b);
}
