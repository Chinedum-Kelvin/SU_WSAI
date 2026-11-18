use crate::expression::Expression;
use crate::field::{FieldDelta, FieldIntegrator};
use crate::perturbation::Perturbation;
use crate::types::{Locality, MuCell, Tick};

fn fail(msg: &str) -> ! {
    panic!("Doctrine violation: {msg}");
}

pub fn assert_mu_monotonic(prev: &MuCell, next: &MuCell) {
    if prev.id() != next.id() {
        fail("mu id changed during condensation");
    }
    if next.density() < prev.density() {
        fail("mu density decreased");
    }
}

pub fn assert_mu_unchanged(expected: &MuCell, current: &MuCell) {
    if expected.id() != current.id()
        || expected.density() != current.density()
        || expected.last_condensation_tick() != current.last_condensation_tick()
    {
        fail("mu mutated outside condensation");
    }
}

pub fn assert_agency_deltas(deltas: &[FieldDelta], fields: &[FieldIntegrator]) {
    for delta in deltas {
        let field = fields
            .iter()
            .find(|f| f.name == delta.name)
            .unwrap_or_else(|| fail("delta emitted for unknown field"));

        if field.upper <= field.lower {
            fail("field bounds invalid");
        }
        if delta.contribution.len() != field.value.len() {
            fail("delta shape does not match field dimension");
        }
        let span = (field.upper - field.lower).abs();
        for v in delta.contribution.iter() {
            if !v.is_finite() {
                fail("agency emitted non-finite delta");
            }
            if v.abs() > span {
                fail("agency emitted unbounded delta");
            }
        }
    }
}

pub fn assert_expression(expr: &Expression) {
    if !expr.residual_uncertainty.is_finite() {
        fail("expression residual uncertainty non-finite");
    }
    for obs in expr.observables.iter() {
        if obs.key.trim().is_empty() {
            fail("expression observable key empty");
        }
        if !obs.value.is_finite() {
            fail("expression observable non-finite");
        }
    }
}

pub fn assert_thresholds_values(
    coherence_min: f64,
    residue_max: f64,
    energy_min: f64,
    delta_mu: f64,
) {
    if let Err(msg) = check_thresholds_values(coherence_min, residue_max, energy_min, delta_mu) {
        fail(msg);
    }
}

/// Non-panicking form of `assert_thresholds_values`, for external input (config files).
pub fn check_thresholds_values(
    coherence_min: f64,
    residue_max: f64,
    energy_min: f64,
    delta_mu: f64,
) -> Result<(), &'static str> {
    let values = [coherence_min, residue_max, energy_min, delta_mu];
    for v in values.iter() {
        if !v.is_finite() {
            return Err("condensation threshold not finite");
        }
        if *v < 0.0 {
            return Err("condensation threshold negative");
        }
    }
    Ok(())
}

/// Ticks must strictly increase on a node. Re-running or rewinding a tick would let
/// the same history condense twice or move `last_condensation_tick` backwards.
pub fn assert_tick_advances(last: Option<Tick>, next: Tick) {
    if let Some(prev) = last {
        if next.0 <= prev.0 {
            fail("tick did not advance");
        }
    }
}

pub fn locality_is_valid(l: &Locality) -> bool {
    !l.region.trim().is_empty()
        && l.coordinates
            .is_none_or(|c| c.iter().all(|v| v.is_finite()))
}

pub fn assert_locality(l: &Locality) {
    if !locality_is_valid(l) {
        fail("locality invalid (empty region or non-finite coordinates)");
    }
}

/// Why an external perturbation was refused. Perturbations are external input,
/// so they are filtered, never allowed to panic the node.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PerturbationRejection {
    NonFinite,
    OtherLocality,
    UnknownField,
    Unbounded,
}

/// Accepts a perturbation only if it is finite, addressed to this node's locality,
/// targets a field the node has, and is no larger than that field's span.
pub fn check_perturbation(
    p: &Perturbation,
    locality: &Locality,
    fields: &[FieldIntegrator],
) -> Result<(), PerturbationRejection> {
    if !p.magnitude.is_finite() || !p.uncertainty.is_finite() {
        return Err(PerturbationRejection::NonFinite);
    }
    if &p.locality != locality {
        return Err(PerturbationRejection::OtherLocality);
    }
    let field = fields
        .iter()
        .find(|f| f.name == p.field)
        .ok_or(PerturbationRejection::UnknownField)?;
    if p.magnitude.abs() > (field.upper - field.lower).abs() {
        return Err(PerturbationRejection::Unbounded);
    }
    Ok(())
}
