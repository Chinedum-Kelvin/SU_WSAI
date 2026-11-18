//! Joins the realm to the kernel through the kernel's public `Agency` trait.
use crate::{Config, Realm};
use wsai_kernel::agency::Agency;
use wsai_kernel::field::FieldDelta;
use wsai_kernel::types::{FieldTarget, Locality, Seed, Tick};

/// Each kernel tick runs one task episode. Informational moves toward the realm's
/// cohesion; Energetic moves toward the share of the budget the 3° central supplied.
/// Deltas are bounded so the kernel's doctrine guard always accepts them.
pub struct CentralsAgency {
    seed: Seed,
    pub realm: Realm,
    /// How far a field moves toward its target per tick (0 to 1).
    pub rate: f64,
    /// Every `central_every` ticks the task needs the 1° central.
    pub central_every: u64,
    /// Every `audit_every` ticks the 1° central audits and may propose a restructuring.
    pub audit_every: u64,
}

impl CentralsAgency {
    pub fn new(seed: Seed, cfg: Config) -> Self {
        Self {
            seed,
            realm: Realm::new(cfg, seed.0),
            rate: 0.2,
            central_every: 1,
            audit_every: 50,
        }
    }
}

impl Agency for CentralsAgency {
    fn id(&self) -> &'static str {
        "three_centrals"
    }

    fn seed(&self) -> Seed {
        self.seed
    }

    fn step(
        &mut self,
        tick: Tick,
        _locality: &Locality,
        fields: &[(FieldTarget, Vec<f64>)],
    ) -> Vec<FieldDelta> {
        let needs_central = self.central_every > 0 && tick.0 % self.central_every == 0;
        let report = self.realm.episode(needs_central);
        if self.audit_every > 0 && tick.0 % self.audit_every == 0 {
            let _ = self.realm.restructure_from_audit();
        }
        let supplied =
            (report.supply.primary + report.supply.secondary) / self.realm.cfg.energy_budget;
        let rate = self.rate.clamp(0.0, 1.0);
        fields
            .iter()
            .filter_map(|(name, values)| {
                let target = match name {
                    FieldTarget::Informational => report.cohesion,
                    FieldTarget::Energetic => supplied,
                    _ => return None,
                };
                Some(FieldDelta {
                    name: name.clone(),
                    // |delta| <= rate * |target - v|, and both lie in the field's range,
                    // so the delta never exceeds the field's span.
                    contribution: values.iter().map(|v| rate * (target - v)).collect(),
                })
            })
            .collect()
    }
}
