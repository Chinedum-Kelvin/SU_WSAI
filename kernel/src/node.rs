use crate::agency::Agency;
use crate::condensation::{
    try_condense, CondensationContext, CondensationOutcome, CondensationThresholds,
};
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
    last_tick: Option<Tick>,
}

impl Node {
    #[allow(clippy::too_many_arguments)] // v0.1 interface, kept under the freeze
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
        doctrine_guard::assert_locality(&locality);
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
            last_tick: None,
        }
    }

    /// Runs a single tick: apply perturbations, let agencies emit deltas, integrate fields, maybe condense.
    pub async fn tick(&mut self, tick: Tick) {
        doctrine_guard::assert_tick_advances(self.last_tick, tick);
        self.last_tick = Some(tick);
        doctrine_guard::assert_mu_unchanged(&self.mu_guard, &self.mu);

        // v0.2: external input is filtered, never trusted. A bad perturbation is
        // counted and dropped; it cannot panic the node or poison a field with NaN.
        let mut incoming: Vec<Perturbation> = Vec::new();
        let mut rejected: usize = 0;
        while let Ok(p) = self.perturbation_rx.try_recv() {
            match doctrine_guard::check_perturbation(&p, &self.locality, &self.fields) {
                Ok(()) => incoming.push(p),
                Err(_) => rejected += 1,
            }
        }
        // v0.2: floating-point addition is not associative, so arrival order could
        // change results once three or more perturbations meet. A canonical order
        // makes every node reach the same state from the same set of inputs.
        incoming.sort_by(canonical_order);

        let mut deltas: Vec<FieldDelta> = incoming
            .iter()
            .map(|p| FieldDelta {
                name: p.field.clone(),
                // Unchanged from v0.1: a perturbation drives component 0 of its field.
                // See DOCTRINE_REVIEW_v0.2.md, decision D1.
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

        let residual_uncertainty = mean_uncertainty(&incoming);
        let ctx = CondensationContext {
            coherence: field_scalar(&self.fields, FieldTarget::Informational),
            // v0.2: was hard-coded to 0.0, so `residue_max` never applied.
            // Residue is now the unresolved uncertainty of this tick's input.
            // See DOCTRINE_REVIEW_v0.2.md, decision D2.
            residue: residual_uncertainty,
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

        let mut observables = derive_observables(&self.fields, &self.locality);
        if rejected > 0 {
            observables.push(Observable {
                key: "rejected_perturbations".to_string(),
                value: rejected as f64,
                locality: self.locality.clone(),
            });
        }

        let expr = Expression {
            timestamp: tick,
            affected: vec![self.locality.clone()],
            observables,
            residual_uncertainty,
        };

        doctrine_guard::assert_expression(&expr);
        let _ = self.expression_tx.send(expr).await;
    }

    pub fn last_tick(&self) -> Option<Tick> {
        self.last_tick
    }
}

fn canonical_order(a: &Perturbation, b: &Perturbation) -> std::cmp::Ordering {
    (
        a.field.tag(),
        a.source,
        a.timestamp.0,
        a.magnitude.to_bits(),
        a.uncertainty.to_bits(),
    )
        .cmp(&(
            b.field.tag(),
            b.source,
            b.timestamp.0,
            b.magnitude.to_bits(),
            b.uncertainty.to_bits(),
        ))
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
