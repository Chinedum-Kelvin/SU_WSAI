//! Three-central intelligence system (N145, N146, N147).
//!
//! See `docs/three_central_design.md` for the specification this code follows.
//! This crate sits outside the kernel, as the kernel's freeze notice requires,
//! and joins it only through the public `Agency` trait (`agency_adapter`).

pub mod agency_adapter;

use rand::{rngs::SmallRng, Rng, SeedableRng};
use serde::Serialize;
use std::collections::{HashMap, VecDeque};

/// Settings for one realm. Defaults follow N145 (twelve steps, twelve centres).
#[derive(Debug, Clone)]
pub struct Config {
    pub n_steps: usize,
    pub conscious_capacity: usize,
    pub learning_rate: f64,
    /// Energy the 3° central can hand out per episode.
    pub energy_budget: f64,
    /// Energy a centre needs to learn fully from one step.
    pub learn_cost: f64,
    /// How slowly cohesion moves (0 = only the last episode counts).
    pub cohesion_smoothing: f64,
    /// Size of a correction by the 1° central that counts as total disagreement.
    pub cohesion_scale: f64,
    /// Spread of the centres' perspectives when they vote.
    pub vote_margin_spread: f64,
    /// The audit proposes a swap only when the worst centre's error is this many times the best.
    pub audit_ratio: f64,
    /// ... and only when the worst centre's error is above this floor.
    pub audit_min_error: f64,
    /// How many of the latest records per centre and step a voter weighs.
    pub vote_window: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            n_steps: 12,
            conscious_capacity: 12,
            learning_rate: 0.05,
            energy_budget: 12.0,
            learn_cost: 1.0,
            cohesion_smoothing: 0.9,
            cohesion_scale: 0.5,
            vote_margin_spread: 0.4,
            audit_ratio: 2.0,
            audit_min_error: 0.01,
            vote_window: 20,
        }
    }
}

/// A centre's way of doing a step: y = a·x + b.
#[derive(Debug, Clone, Copy, PartialEq, Serialize)]
pub struct Method {
    pub a: f64,
    pub b: f64,
}

impl Method {
    pub const BLANK: Method = Method { a: 1.0, b: 0.0 };
    pub fn apply(&self, x: f64) -> f64 {
        self.a * x + self.b
    }
}

/// "Each centre (including the central) keeps a record of its method" (N145).
#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct Record {
    pub episode: u64,
    pub centre: usize,
    pub step: usize,
    pub error: f64,
    pub method: Method,
}

/// A specialised centre. All start identical; they become specialists by practice (N146).
#[derive(Debug, Clone)]
pub struct Centre {
    pub id: usize,
    pub step: usize,
    methods: HashMap<usize, Method>,
    /// "The dead space": other centres' records, kept until called upon (N145).
    hibernated: Vec<Record>,
    /// Running mean of absolute error on the current step.
    pub recent_error: f64,
    /// How much it has done (N147: contribution).
    pub contribution: u64,
    /// Its size (N147: capacity).
    pub capacity: f64,
    /// What it has done: number of distinct steps it has held (N147: complexity).
    pub complexity: usize,
}

impl Centre {
    fn new(id: usize, step: usize) -> Self {
        Self {
            id,
            step,
            methods: HashMap::new(),
            hibernated: Vec::new(),
            recent_error: 0.0,
            contribution: 0,
            capacity: 1.0,
            complexity: 1,
        }
    }

    pub fn method_for(&self, step: usize) -> Method {
        *self.methods.get(&step).unwrap_or(&Method::BLANK)
    }

    pub fn knows(&self, step: usize) -> bool {
        self.methods.contains_key(&step)
    }

    fn run(&self, input: f64) -> f64 {
        self.method_for(self.step).apply(input)
    }

    /// Learns from its own error, in proportion to the energy it was given.
    fn learn(&mut self, input: f64, error: f64, lr: f64, energy_fraction: f64) {
        let step = self.step;
        let m = self.methods.entry(step).or_insert(Method::BLANK);
        let rate = lr * energy_fraction.clamp(0.0, 1.0);
        m.a -= rate * error * input;
        m.b -= rate * error;
        self.recent_error = 0.9 * self.recent_error + 0.1 * error.abs();
        self.contribution += 1;
    }

    fn receive(&mut self, r: &Record) {
        if r.centre != self.id {
            self.hibernated.push(r.clone());
        }
    }

    /// Calls a hibernated secret back into use: the best method anyone recorded for this step.
    pub fn recall(&self, step: usize) -> Option<Record> {
        self.hibernated
            .iter()
            .filter(|r| r.step == step)
            .min_by(|a, b| a.error.abs().total_cmp(&b.error.abs()))
            .cloned()
    }

    pub fn hibernated_len(&self) -> usize {
        self.hibernated.len()
    }
}

/// A change to the realm's structure. Only the 1° central may propose one (N146).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
pub enum Proposal {
    /// Exchange the centres that hold two steps.
    Swap { step_a: usize, step_b: usize },
}

/// "Every information it has on that particular issue and everything related to it,
/// and all that it used to come to its conclusion" (N146).
#[derive(Debug, Clone, Serialize)]
pub struct Disclosure {
    pub proposal: Proposal,
    pub records: Vec<Record>,
    pub reasoning: Vec<(String, f64)>,
}

/// Only totals reach the 1° central; ballots stay with the 2° central.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
pub struct VoteResult {
    pub yes: usize,
    pub no: usize,
    pub passed: bool,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
pub enum RestructureOutcome {
    /// The central held back a record that touches the proposal.
    RefusedIncompleteDisclosure,
    /// The disclosure contains a record that is not in the central's catalogue.
    RefusedUnfoundedDisclosure,
    RefusedInvalid,
    Voted(VoteResult),
}

/// The 1° central: presents, administers, audits, and is aware (N145, N147).
#[derive(Debug, Clone)]
pub struct Primary {
    correction: f64,
    /// Subconscious catalogue of every record from every centre, its own included.
    catalogue: Vec<Record>,
    /// Conscious, short-term memory.
    conscious: VecDeque<Record>,
    capacity: usize,
}

impl Primary {
    fn new(capacity: usize) -> Self {
        Self {
            correction: 0.0,
            catalogue: Vec::new(),
            conscious: VecDeque::new(),
            capacity,
        }
    }

    /// "Presents (i.e fine tune, improve …) it as its output" (N145).
    fn present(&self, specialists_output: f64) -> f64 {
        specialists_output + self.correction
    }

    fn learn(&mut self, error: f64, lr: f64, energy_fraction: f64) {
        self.correction -= lr * energy_fraction.clamp(0.0, 1.0) * error;
    }

    fn remember(&mut self, r: &Record) {
        self.catalogue.push(r.clone());
        self.conscious.push_back(r.clone());
        while self.conscious.len() > self.capacity {
            self.conscious.pop_front();
        }
    }

    pub fn catalogue(&self) -> &[Record] {
        &self.catalogue
    }

    /// Awareness: what is in conscious memory now.
    pub fn conscious(&self) -> impl Iterator<Item = &Record> {
        self.conscious.iter()
    }

    pub fn correction(&self) -> f64 {
        self.correction
    }

    /// Audit: if the weakest centre is far behind the strongest, propose that they swap steps.
    fn audit(&self, centres: &[Centre], cfg: &Config) -> Option<Proposal> {
        let worst = centres
            .iter()
            .max_by(|a, b| a.recent_error.total_cmp(&b.recent_error))?;
        let best = centres
            .iter()
            .min_by(|a, b| a.recent_error.total_cmp(&b.recent_error))?;
        if worst.id != best.id
            && worst.recent_error > cfg.audit_min_error
            && worst.recent_error > cfg.audit_ratio * best.recent_error.max(1e-9)
        {
            Some(Proposal::Swap {
                step_a: worst.step,
                step_b: best.step,
            })
        } else {
            None
        }
    }

    /// Everything the central holds that touches the proposal: every record about the
    /// steps it names or the centres now holding them.
    pub fn disclose(&self, proposal: Proposal, assignments: &[usize]) -> Disclosure {
        let Proposal::Swap { step_a, step_b } = proposal;
        let (ca, cb) = (assignments[step_a], assignments[step_b]);
        let records: Vec<Record> = self
            .catalogue
            .iter()
            .filter(|r| r.step == step_a || r.step == step_b || r.centre == ca || r.centre == cb)
            .cloned()
            .collect();
        let reasoning = vec![
            (
                format!("mean |error| of centre {ca} on step {step_a}"),
                mean_err(&records, ca, Some(step_a)),
            ),
            (
                format!("mean |error| of centre {cb} on step {step_b}"),
                mean_err(&records, cb, Some(step_b)),
            ),
        ];
        Disclosure {
            proposal,
            records,
            reasoning,
        }
    }
}

fn mean_err(records: &[Record], centre: usize, step: Option<usize>) -> f64 {
    let v: Vec<f64> = records
        .iter()
        .filter(|r| r.centre == centre && step.is_none_or(|s| r.step == s))
        .map(|r| r.error.abs())
        .collect();
    if v.is_empty() {
        f64::NAN
    } else {
        v.iter().sum::<f64>() / v.len() as f64
    }
}

/// The 2° central: all specialised centres acting as one; the vote and the mother (N146, N147).
#[derive(Debug, Clone, Default)]
pub struct Secondary;

impl Secondary {
    /// The skeleton fleshed by the centres: weight = contribution × capacity × complexity (N147).
    pub fn weights(&self, centres: &[Centre]) -> Vec<f64> {
        let raw: Vec<f64> = centres
            .iter()
            .map(|c| (c.contribution.max(1) as f64) * c.capacity * c.complexity as f64)
            .collect();
        let total: f64 = raw.iter().sum();
        raw.iter().map(|w| w / total).collect()
    }

    /// Majority vote of the specialised centres, judged only on the disclosure.
    /// The 1° central does not take part and cannot see ballots (N146).
    ///
    /// Each voter compares the recent errors on the two steps now with what it expects
    /// after the swap: a centre's own recent record on its new step if it has one,
    /// otherwise the best record anyone disclosed for that step, which is what the
    /// mother role would seed it with.
    fn vote(
        &self,
        centres: &[Centre],
        d: &Disclosure,
        assignments: &[usize],
        cfg: &Config,
    ) -> VoteResult {
        let Proposal::Swap { step_a, step_b } = d.proposal;
        let (ca, cb) = (assignments[step_a], assignments[step_b]);
        let w = cfg.vote_window;
        let now = recent_err(&d.records, ca, step_a, w).unwrap_or(0.0)
            + recent_err(&d.records, cb, step_b, w).unwrap_or(0.0);
        let est = |c: usize, s: usize| {
            recent_err(&d.records, c, s, w).unwrap_or_else(|| {
                d.records
                    .iter()
                    .filter(|r| r.step == s && r.centre != c)
                    .map(|r| r.error.abs())
                    .fold(f64::INFINITY, f64::min)
            })
        };
        let after = est(ca, step_b) + est(cb, step_a);
        let mut yes = 0;
        for c in centres {
            // "All identical but with varying perspectives" (N145): each centre asks for a
            // different margin of improvement before it agrees.
            let h = ((c.id as u64).wrapping_mul(0x9E37_79B9_7F4A_7C15) >> 11) as f64
                / (1u64 << 53) as f64;
            let margin = cfg.vote_margin_spread * (h - 0.5);
            if now > after * (1.0 + margin) {
                yes += 1;
            }
        }
        let no = centres.len() - yes;
        VoteResult {
            yes,
            no,
            passed: yes * 2 > centres.len(),
        }
    }

    /// The mother role: seed a centre taking a new step from its own recalled secrets,
    /// or failing that from the weighted framework of the peers who know the step.
    fn nurture(&self, centres: &[Centre], target: usize, step: usize) -> Method {
        if let Some(r) = centres[target].recall(step) {
            return r.method;
        }
        let w = self.weights(centres);
        let (mut a, mut b, mut tw) = (0.0, 0.0, 0.0);
        for (c, wi) in centres.iter().zip(w) {
            if c.id != target && c.knows(step) {
                let m = c.method_for(step);
                a += wi * m.a;
                b += wi * m.b;
                tw += wi;
            }
        }
        if tw > 0.0 {
            Method {
                a: a / tw,
                b: b / tw,
            }
        } else {
            Method::BLANK
        }
    }
}

/// Mean |error| of a centre's latest `window` records on a step, if it has any.
fn recent_err(records: &[Record], centre: usize, step: usize, window: usize) -> Option<f64> {
    let v: Vec<f64> = records
        .iter()
        .rev()
        .filter(|r| r.centre == centre && r.step == step)
        .take(window)
        .map(|r| r.error.abs())
        .collect();
    if v.is_empty() {
        None
    } else {
        Some(v.iter().sum::<f64>() / v.len() as f64)
    }
}

/// Energy handed out for one episode.
#[derive(Debug, Clone, Copy, PartialEq, Serialize)]
pub struct Supply {
    pub primary: f64,
    pub secondary: f64,
    pub held_back: f64,
}

/// The 3° central: "not an artificial intelligence … an algorithm nicely hardcoded",
/// "an independent entity" (N147). It has no learning and no reference to the others.
#[derive(Debug, Clone)]
pub struct Tertiary {
    cohesion: f64,
}

impl Tertiary {
    fn new() -> Self {
        Self { cohesion: 0.5 }
    }

    pub fn cohesion(&self) -> f64 {
        self.cohesion
    }

    /// Reads cohesion from the record of one episode: how far the 1° central had to move
    /// the 2° central's output.
    fn observe(&mut self, specialists_output: f64, presented: f64, cfg: &Config) {
        let c = (-(presented - specialists_output).abs() / cfg.cohesion_scale).exp();
        self.cohesion = cfg.cohesion_smoothing * self.cohesion + (1.0 - cfg.cohesion_smoothing) * c;
    }

    /// "At the required proportions (by the general measurement)" and "highly dependent on
    /// the cohesion": total = budget × cohesion, split by demand.
    pub fn supply(&self, budget: f64, demand_primary: f64, demand_secondary: f64) -> Supply {
        let total = budget * self.cohesion;
        let d = demand_primary + demand_secondary;
        let primary = if d > 0.0 {
            total * demand_primary / d
        } else {
            0.0
        };
        Supply {
            primary,
            secondary: total - primary,
            held_back: budget - total,
        }
    }
}

/// What one task episode produced.
#[derive(Debug, Clone, Copy, PartialEq, Serialize)]
pub struct EpisodeReport {
    pub episode: u64,
    pub used_central: bool,
    pub error: f64,
    pub cohesion: f64,
    pub supply: Supply,
}

/// The whole system: centres, the three centrals, and the structure (who holds which step).
pub struct Realm {
    pub cfg: Config,
    centres: Vec<Centre>,
    primary: Primary,
    secondary: Secondary,
    tertiary: Tertiary,
    /// step -> index of the centre that holds it.
    assignments: Vec<usize>,
    truth: Vec<Method>,
    rng: SmallRng,
    episode: u64,
}

impl Realm {
    pub fn new(cfg: Config, seed: u64) -> Self {
        assert!(cfg.n_steps >= 2, "a realm needs at least two steps");
        let mut rng = SmallRng::seed_from_u64(seed);
        let truth = (0..cfg.n_steps)
            .map(|_| Method {
                a: rng.gen_range(0.8..1.2),
                b: rng.gen_range(-0.2..0.2),
            })
            .collect();
        let centres = (0..cfg.n_steps).map(|i| Centre::new(i, i)).collect();
        let assignments = (0..cfg.n_steps).collect();
        let primary = Primary::new(cfg.conscious_capacity);
        Self {
            cfg,
            centres,
            primary,
            secondary: Secondary,
            tertiary: Tertiary::new(),
            assignments,
            truth,
            rng,
            episode: 0,
        }
    }

    pub fn centres(&self) -> &[Centre] {
        &self.centres
    }
    pub fn primary(&self) -> &Primary {
        &self.primary
    }
    pub fn secondary(&self) -> &Secondary {
        &self.secondary
    }
    pub fn tertiary(&self) -> &Tertiary {
        &self.tertiary
    }
    pub fn assignments(&self) -> &[usize] {
        &self.assignments
    }

    /// Runs one task through the steps. `needs_central = false` ends at the last
    /// specialised step (N146); records still go to everyone.
    pub fn episode(&mut self, needs_central: bool) -> EpisodeReport {
        self.episode += 1;
        let n = self.cfg.n_steps;
        let supply = self.tertiary.supply(
            self.cfg.energy_budget,
            if needs_central { 1.0 } else { 0.0 },
            n as f64,
        );
        let per_centre = supply.secondary / n as f64;
        let centre_fraction = per_centre / self.cfg.learn_cost;
        let x: f64 = self.rng.gen_range(-1.0..1.0);
        let (mut input, mut true_z) = (x, x);
        let mut records = Vec::with_capacity(n);
        for step in 0..n {
            let ci = self.assignments[step];
            let truth = self.truth[step];
            let c = &mut self.centres[ci];
            let y = c.run(input);
            let err = y - truth.apply(input);
            c.learn(input, err, self.cfg.learning_rate, centre_fraction);
            records.push(Record {
                episode: self.episode,
                centre: ci,
                step,
                error: err,
                method: c.method_for(step),
            });
            true_z = truth.apply(true_z);
            input = y;
        }
        let specialists_output = input;
        let error = if needs_central {
            let presented = self.primary.present(specialists_output);
            let e = presented - true_z;
            self.primary.learn(
                e,
                self.cfg.learning_rate,
                supply.primary / self.cfg.learn_cost,
            );
            self.tertiary
                .observe(specialists_output, presented, &self.cfg);
            e
        } else {
            specialists_output - true_z
        };
        // Business secrets: every record to every centre and to the central.
        for r in &records {
            for c in self.centres.iter_mut() {
                c.receive(r);
            }
            self.primary.remember(r);
        }
        EpisodeReport {
            episode: self.episode,
            used_central: needs_central,
            error,
            cohesion: self.tertiary.cohesion,
            supply,
        }
    }

    /// The 1° central's audit, if it finds something to restructure.
    pub fn audit(&self) -> Option<Proposal> {
        self.primary.audit(&self.centres, &self.cfg)
    }

    /// The 1° central's full disclosure for a proposal.
    pub fn disclose(&self, p: Proposal) -> Disclosure {
        self.primary.disclose(p, &self.assignments)
    }

    /// Restructuring (N146): refused unless the disclosure is complete; then voted on by
    /// the specialised centres alone; applied only if a strict majority agrees.
    /// There is no other path that changes `assignments`.
    pub fn restructure(&mut self, d: &Disclosure) -> RestructureOutcome {
        let Proposal::Swap { step_a, step_b } = d.proposal;
        if step_a == step_b || step_a >= self.cfg.n_steps || step_b >= self.cfg.n_steps {
            return RestructureOutcome::RefusedInvalid;
        }
        let required = self.primary.disclose(d.proposal, &self.assignments).records;
        if required.iter().any(|r| !d.records.contains(r)) {
            return RestructureOutcome::RefusedIncompleteDisclosure;
        }
        if d.records
            .iter()
            .any(|r| !self.primary.catalogue.contains(r))
        {
            return RestructureOutcome::RefusedUnfoundedDisclosure;
        }
        let result = self
            .secondary
            .vote(&self.centres, d, &self.assignments, &self.cfg);
        if result.passed {
            let (ca, cb) = (self.assignments[step_a], self.assignments[step_b]);
            self.assignments.swap(step_a, step_b);
            for (c, s) in [(ca, step_b), (cb, step_a)] {
                if !self.centres[c].knows(s) {
                    let m = self.secondary.nurture(&self.centres, c, s);
                    self.centres[c].methods.insert(s, m);
                    self.centres[c].complexity += 1;
                }
                self.centres[c].step = s;
                self.centres[c].recent_error = 0.0;
            }
        }
        RestructureOutcome::Voted(result)
    }

    /// Audit, disclose fully, and put it to the vote.
    pub fn restructure_from_audit(&mut self) -> Option<RestructureOutcome> {
        let p = self.audit()?;
        let d = self.disclose(p);
        Some(self.restructure(&d))
    }

    /// For tests and experiments: make one centre bad at its step.
    pub fn impair(&mut self, centre: usize, method: Method) {
        let s = self.centres[centre].step;
        self.centres[centre].methods.insert(s, method);
    }
}
