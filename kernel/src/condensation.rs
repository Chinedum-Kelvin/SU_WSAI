use crate::doctrine_guard;
use crate::types::{MuCell, ParameterIsland, Tick};
use serde::{Deserialize, Serialize};
use std::path::Path;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CondensationThresholds {
    coherence_min: f64,
    residue_max: f64,
    energy_min: f64,
    delta_mu: f64,
}

impl CondensationThresholds {
    pub fn coherence_min(&self) -> f64 {
        self.coherence_min
    }

    pub fn residue_max(&self) -> f64 {
        self.residue_max
    }

    pub fn energy_min(&self) -> f64 {
        self.energy_min
    }

    pub fn delta_mu(&self) -> f64 {
        self.delta_mu
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CondensationContext {
    pub coherence: f64,
    pub residue: f64,
    pub energy_available: f64,
}

#[derive(Debug, Clone)]
pub struct CondensationOutcome {
    pub new_mu: MuCell,
    pub new_island: ParameterIsland,
}

#[derive(Debug, thiserror::Error)]
pub enum CondensationError {
    #[error("predicate not satisfied")]
    NotReady,
    #[error("config error: {0}")]
    Config(String),
}

pub fn load_thresholds(path: impl AsRef<Path>) -> Result<CondensationThresholds, CondensationError> {
    let content = std::fs::read_to_string(path.as_ref())
        .map_err(|e| CondensationError::Config(e.to_string()))?;
    let thresholds: CondensationThresholds = toml::from_str(&content)
        .map_err(|e| CondensationError::Config(e.to_string()))?;
    doctrine_guard::assert_thresholds_values(
        thresholds.coherence_min(),
        thresholds.residue_max(),
        thresholds.energy_min(),
        thresholds.delta_mu(),
    );
    Ok(thresholds)
}

/// Returns a new MuCell and ParameterIsland only when condensation succeeds.
pub fn try_condense(
    mu: &MuCell,
    island: &ParameterIsland,
    ctx: &CondensationContext,
    thresholds: &CondensationThresholds,
    tick: Tick,
) -> Result<CondensationOutcome, CondensationError> {
    if ctx.coherence >= thresholds.coherence_min()
        && ctx.residue <= thresholds.residue_max()
        && ctx.energy_available >= thresholds.energy_min()
    {
        let new_mu = mu.with_condensation(thresholds.delta_mu(), tick);
        doctrine_guard::assert_mu_monotonic(mu, &new_mu);

        let mut new_island = island.clone();
        new_island.version = new_island.version.saturating_add(1);

        Ok(CondensationOutcome { new_mu, new_island })
    } else {
        Err(CondensationError::NotReady)
    }
}
