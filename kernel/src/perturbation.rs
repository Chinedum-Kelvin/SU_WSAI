use crate::types::{FieldTarget, Locality, Tick};
use serde::{Deserialize, Serialize};
use uuid::Uuid;

/// All external inputs are perturbations; no imperative commands.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Perturbation {
    pub source: Uuid,
    pub timestamp: Tick,
    pub magnitude: f64,
    pub locality: Locality,
    pub uncertainty: f64,
    pub field: FieldTarget,
}
