use crate::field::FieldDelta;
use crate::types::{derive_agency_seed, FieldTarget, Locality, Seed, Tick};
use rand::{rngs::SmallRng, RngCore, SeedableRng};

/// Agencies are local and opaque; they only emit FieldDelta values.
pub trait Agency: Send + Sync {
    fn id(&self) -> &'static str;
    fn seed(&self) -> Seed;

    fn step(
        &mut self,
        tick: Tick,
        locality: &Locality,
        fields_snapshot: &[(FieldTarget, Vec<f64>)],
    ) -> Vec<FieldDelta>;
}

pub fn rng_for_tick(seed: Seed, tick: Tick) -> SmallRng {
    SmallRng::seed_from_u64(derive_agency_seed(seed, tick))
}

/// Minimal agency example. Replace with concrete agencies as needed.
pub struct ReactiveAgency {
    seed: Seed,
    energy_cap: f64,
}

impl ReactiveAgency {
    pub fn new(seed: Seed, energy_cap: f64) -> Self {
        Self { seed, energy_cap }
    }
}

impl Agency for ReactiveAgency {
    fn id(&self) -> &'static str {
        "reactive"
    }

    fn seed(&self) -> Seed {
        self.seed
    }

    fn step(
        &mut self,
        tick: Tick,
        _locality: &Locality,
        fields_snapshot: &[(FieldTarget, Vec<f64>)],
    ) -> Vec<FieldDelta> {
        let mut rng = rng_for_tick(self.seed, tick);
        let jitter = (rng.next_u64() as f64 / u64::MAX as f64 - 0.5) * 0.01;

        fields_snapshot
            .iter()
            .filter(|(name, _)| matches!(name, FieldTarget::Energetic))
            .map(|(name, values)| FieldDelta {
                name: name.clone(),
                contribution: values
                    .iter()
                    .map(|v| (-0.05 * v).clamp(-self.energy_cap, self.energy_cap) + jitter)
                    .collect(),
            })
            .collect()
    }
}
