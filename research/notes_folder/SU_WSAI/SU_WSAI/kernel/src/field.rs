use crate::types::{derive_field_seed, FieldTarget, Locality, Seed, Tick};
use rand::{rngs::SmallRng, RngCore, SeedableRng};
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FieldIntegrator {
    pub name: FieldTarget,
    pub value: Vec<f64>,
    pub lower: f64,
    pub upper: f64,
    pub decay: f64,
    pub noise_scale: f64,
}

#[derive(Debug, Clone)]
pub struct FieldDelta {
    pub name: FieldTarget,
    pub contribution: Vec<f64>,
}

impl FieldIntegrator {
    pub fn integrate(
        &mut self,
        deltas: &[FieldDelta],
        tick: Tick,
        kernel_seed: Seed,
        locality: &Locality,
    ) {
        let mut acc = vec![0.0; self.value.len()];
        for delta in deltas {
            if delta.name == self.name {
                for (i, v) in delta.contribution.iter().enumerate() {
                    if let Some(slot) = acc.get_mut(i) {
                        *slot += v;
                    }
                }
            }
        }

        let seed = derive_field_seed(kernel_seed, tick, locality, &self.name);
        let mut rng = SmallRng::seed_from_u64(seed);

        for (i, slot) in self.value.iter_mut().enumerate() {
            let mut next = (*slot * (1.0 - self.decay)) + acc[i];
            if self.noise_scale != 0.0 {
                let n = (rng.next_u64() as f64 / u64::MAX as f64) - 0.5;
                next += self.noise_scale * n;
            }
            *slot = next.clamp(self.lower, self.upper);
        }
    }
}
