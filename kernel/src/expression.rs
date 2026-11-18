use crate::types::{Locality, Tick};
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct Observable {
    pub key: String,
    pub value: f64,
    pub locality: Locality,
}

/// Expressions are derived observables suitable for rendering only.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct Expression {
    pub timestamp: Tick,
    pub affected: Vec<Locality>,
    pub observables: Vec<Observable>,
    pub residual_uncertainty: f64,
}
