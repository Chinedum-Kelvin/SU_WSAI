use serde::{Deserialize, Serialize};
use uuid::Uuid;

#[derive(Debug, Copy, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct Tick(pub u64);

#[derive(Debug, Copy, Clone, Serialize, Deserialize)]
pub struct Seed(pub u64);

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq, Hash)]
pub enum FieldTarget {
    Energetic,
    Circulatory,
    Informational,
    Affective,
}

impl FieldTarget {
    pub fn tag(&self) -> u8 {
        match self {
            FieldTarget::Energetic => 1,
            FieldTarget::Circulatory => 2,
            FieldTarget::Informational => 3,
            FieldTarget::Affective => 4,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Locality {
    pub region: String,
    pub coordinates: Option<[f64; 3]>,
}

// v0.2: `f64` has no `Eq`/`Hash`, so the v0.1 derive did not compile.
// Equality and hashing compare the exact bit pattern of each coordinate,
// which keeps `Eq` and `Hash` consistent (0.0 and -0.0 are different places;
// non-finite coordinates are rejected by `doctrine_guard::locality_is_valid`).
impl PartialEq for Locality {
    fn eq(&self, other: &Self) -> bool {
        self.region == other.region
            && coord_bits(&self.coordinates) == coord_bits(&other.coordinates)
    }
}

impl Eq for Locality {}

impl std::hash::Hash for Locality {
    fn hash<H: std::hash::Hasher>(&self, state: &mut H) {
        self.region.hash(state);
        coord_bits(&self.coordinates).hash(state);
    }
}

fn coord_bits(c: &Option<[f64; 3]>) -> Option<[u64; 3]> {
    c.map(|v| [v[0].to_bits(), v[1].to_bits(), v[2].to_bits()])
}

/// Identity invariant cell. Immutable; replaced only on condensation.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MuCell {
    id: Uuid,
    density: f64,
    last_condensation_tick: u64,
}

impl MuCell {
    pub fn new(id: Uuid, density: f64, last_condensation_tick: u64) -> Self {
        Self {
            id,
            density,
            last_condensation_tick,
        }
    }

    pub fn id(&self) -> Uuid {
        self.id
    }

    pub fn density(&self) -> f64 {
        self.density
    }

    pub fn last_condensation_tick(&self) -> u64 {
        self.last_condensation_tick
    }

    pub fn with_condensation(&self, delta: f64, tick: Tick) -> Self {
        Self {
            id: self.id,
            density: self.density + delta,
            last_condensation_tick: tick.0,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ParameterIsland {
    pub id: Uuid,
    pub version: u64,
    pub payload: serde_json::Value,
}

/// Deterministic, identity-local seed derivation helpers.
pub(crate) fn derive_agency_seed(agency_seed: Seed, tick: Tick) -> u64 {
    let mut h = Fnv1a64::new();
    h.update_u64(agency_seed.0);
    h.update_u64(tick.0);
    h.finish()
}

pub(crate) fn derive_field_seed(
    kernel_seed: Seed,
    tick: Tick,
    locality: &Locality,
    field: &FieldTarget,
) -> u64 {
    let mut h = Fnv1a64::new();
    h.update_u64(kernel_seed.0);
    h.update_u64(tick.0);
    h.update_bytes(locality.region.as_bytes());
    if let Some(coords) = locality.coordinates {
        for c in coords {
            h.update_bytes(&c.to_le_bytes());
        }
    }
    h.update_u8(field.tag());
    h.finish()
}

struct Fnv1a64(u64);

impl Fnv1a64 {
    const OFFSET: u64 = 0xcbf29ce484222325;
    const PRIME: u64 = 0x100000001b3;

    fn new() -> Self {
        Self(Self::OFFSET)
    }

    fn update_bytes(&mut self, bytes: &[u8]) {
        for b in bytes {
            self.0 = self.0.wrapping_mul(Self::PRIME).wrapping_add(*b as u64 + 1);
        }
    }

    fn update_u64(&mut self, v: u64) {
        self.update_bytes(&v.to_le_bytes());
    }

    fn update_u8(&mut self, v: u8) {
        self.update_bytes(&[v]);
    }

    fn finish(self) -> u64 {
        self.0
    }
}
