//! The realm runs inside an unchanged kernel node, through the public Agency trait.
use tokio::sync::mpsc;
use uuid::Uuid;
use wsai_centrals::agency_adapter::CentralsAgency;
use wsai_centrals::Config;
use wsai_kernel::agency::Agency;
use wsai_kernel::condensation::load_thresholds;
use wsai_kernel::field::FieldIntegrator;
use wsai_kernel::node::Node;
use wsai_kernel::types::{FieldTarget, Locality, MuCell, ParameterIsland, Seed, Tick};

fn unit_field(name: FieldTarget) -> FieldIntegrator {
    FieldIntegrator {
        name,
        value: vec![0.0],
        lower: 0.0,
        upper: 1.0,
        decay: 0.0,
        noise_scale: 0.0,
    }
}

#[tokio::test]
async fn identity_condenses_only_once_the_centrals_cohere() {
    let cfg_path =
        std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../config/condensation.toml");
    let (_ptx, prx) = mpsc::channel(4);
    let (etx, mut erx) = mpsc::channel(1024);
    let agency = CentralsAgency::new(Seed(11), Config::default());
    let mut node = Node::new(
        Locality {
            region: "realm".into(),
            coordinates: None,
        },
        MuCell::new(Uuid::from_u128(1), 0.0, 0),
        ParameterIsland {
            id: Uuid::from_u128(2),
            version: 0,
            payload: serde_json::json!({}),
        },
        vec![
            unit_field(FieldTarget::Energetic),
            unit_field(FieldTarget::Informational),
        ],
        vec![Box::new(agency) as Box<dyn Agency>],
        prx,
        etx,
        Seed(42),
        load_thresholds(cfg_path).unwrap(),
    );
    let mut first_condensation = None;
    for t in 1..=600u64 {
        node.tick(Tick(t)).await;
        let _ = erx.recv().await;
        if first_condensation.is_none() && node.mu.density() > 0.0 {
            first_condensation = Some(t);
        }
    }
    let t = first_condensation.expect("identity should condense once the realm coheres");
    assert!(t > 1, "it must not condense before the realm has learned");
    assert!(node.mu.density() > 0.0);
    let info = node
        .fields
        .iter()
        .find(|f| f.name == FieldTarget::Informational)
        .unwrap()
        .value[0];
    assert!(info >= 0.8, "Informational field tracks cohesion: {info}");
    println!(
        "first condensation at tick {t}; density {}",
        node.mu.density()
    );
}
