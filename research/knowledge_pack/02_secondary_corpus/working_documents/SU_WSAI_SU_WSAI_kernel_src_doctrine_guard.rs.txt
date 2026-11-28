use crate::expression::Expression;
use crate::field::{FieldDelta, FieldIntegrator};
use crate::types::MuCell;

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
    let values = [coherence_min, residue_max, energy_min, delta_mu];
    for v in values.iter() {
        if !v.is_finite() {
            fail("condensation threshold not finite");
        }
        if *v < 0.0 {
            fail("condensation threshold negative");
        }
    }
}
