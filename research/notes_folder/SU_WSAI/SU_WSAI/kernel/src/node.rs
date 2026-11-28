use crate::agency::Agency;
use crate::condensation::{try_condense, CondensationContext, CondensationOutcome, CondensationThresholds};
use crate::doctrine_guard;
use crate::expression::{Expression, Observable};
use crate::field::{FieldDelta, FieldIntegrator};
use crate::perturbation::Perturbation;
use crate::types::{FieldTarget, Locality, MuCell, ParameterIsland, Seed, Tick};
use tokio::sync::mpsc::{Receiver, Sender};

/// Local node: event-driven; no global authority; fields reconstructed on start.
pub struct Node {
    pub locality: Locality,
    pub mu: MuCell,
    pub island: ParameterIsland,
    pub fields: Vec<FieldIntegrator>,
    pub agencies: Vec<Box<dyn Agency>>,
    pub perturbation_rx: Receiver<Perturbation>,
    pub expression_tx: Sender<Expression>,
    pub kernel_seed: Seed,
    pub thresholds: CondensationThresholds,
    mu_guard: MuCell,
}

impl Node {
    pub fn new(
        locality: Locality,
        mu: MuCell,
        island: ParameterIsland,
        fields: Vec<FieldIntegrator>,
        agencies: Vec<Box<dyn Agency>>,
        perturbation_rx: Receiver<Perturbation>,
        expression_tx: Sender<Expression>,
        kernel_seed: Seed,
        thresholds: CondensationThresholds,
    ) -> Self {
        Self {
            locality,
            mu_guard: mu.clone(),
            mu,
            island,
            fields,
            agencies,
            perturbation_rx,
            expression_tx,
            kernel_seed,
            thresholds,
        }
    }

    /// Runs a single tick: apply perturbations, let agencies emit deltas, integrate fields, maybe condense.
    pub async fn tick(&mut self, tick: Tick) {
        doctrine_guard::assert_mu_unchanged(&self.mu_guard, &self.mu);

        let mut incoming: Vec<Perturbation> = Vec::new();
        while let Ok(p) = self.perturbation_rx.try_recv() {
            incoming.push(p);
        }

        let mut deltas: Vec<FieldDelta> = incoming
            .iter()
            .map(|p| FieldDelta {
                name: p.field.clone(),
                contribution: vec![p.magnitude],
            })
            .collect();

        let snapshot: Vec<(FieldTarget, Vec<f64>)> = self
            .fields
            .iter()
            .map(|f| (f.name.clone(), f.value.clone()))
            .collect();

        for agency in self.agencies.iter_mut() {
            let out = agency.step(tick, &self.locality, &snapshot);
            doctrine_guard::assert_agency_deltas(&out, &self.fields);
            deltas.extend(out);
        }

        for field in self.fields.iter_mut() {
            field.integrate(&deltas, tick, self.kernel_seed, &self.locality);
        }

        let ctx = CondensationContext {
            coherence: field_scalar(&self.fields, FieldTarget::Informational),
            residue: 0.0,
            energy_available: field_scalar(&self.fields, FieldTarget::Energetic),
        };

        let mut condensed = false;
        if let Ok(CondensationOutcome { new_mu, new_island }) =
            try_condense(&self.mu, &self.island, &ctx, &self.thresholds, tick)
        {
            self.mu = new_mu;
            self.island = new_island;
            self.mu_guard = self.mu.clone();
            condensed = true;
        }
        if !condensed {
            doctrine_guard::assert_mu_unchanged(&self.mu_guard, &self.mu);
        }

        let expr = Expression {
            timestamp: tick,
            affected: vec![self.locality.clone()],
            observables: derive_observables(&self.fields, &self.locality),
            residual_uncertainty: mean_uncertainty(&incoming),
        };

        doctrine_guard::assert_expression(&expr);
        let _ = self.expression_tx.send(expr).await;
    }
}

fn field_scalar(fields: &[FieldIntegrator], target: FieldTarget) -> f64 {
    fields
        .iter()
        .find(|f| f.name == target)
        .map(|f| mean_abs(&f.value))
        .unwrap_or(0.0)
}

fn mean_abs(values: &[f64]) -> f64 {
    if values.is_empty() {
        return 0.0;
    }
    let sum: f64 = values.iter().map(|v| v.abs()).sum();
    sum / values.len() as f64
}

fn derive_observables(fields: &[FieldIntegrator], locality: &Locality) -> Vec<Observable> {
    fields
        .iter()
        .map(|f| {
            let key = match f.name {
                FieldTarget::Energetic => "energetic_intensity",
                FieldTarget::Circulatory => "circulatory_load",
                FieldTarget::Informational => "informational_variance",
                FieldTarget::Affective => "affective_tension",
            };
            Observable {
                key: key.to_string(),
                value: mean_abs(&f.value),
                locality: locality.clone(),
            }
        })
        .collect()
}

fn mean_uncertainty(incoming: &[Perturbation]) -> f64 {
    if incoming.is_empty() {
        return 0.0;
    }
    let sum: f64 = incoming.iter().map(|p| p.uncertainty.abs()).sum();
    sum / incoming.len() as f64
}
