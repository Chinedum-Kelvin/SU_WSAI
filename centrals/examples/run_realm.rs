//! cargo run -p wsai_centrals --example run_realm -- [episodes] [seed]
use wsai_centrals::{Config, Realm};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let episodes: u64 = args.get(1).and_then(|s| s.parse().ok()).unwrap_or(2000);
    let seed: u64 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(7);
    let mut realm = Realm::new(Config::default(), seed);
    let mut window = Vec::new();
    for e in 1..=episodes {
        let r = realm.episode(true);
        window.push(r.error.abs());
        if e % 100 == 0 {
            if let Some(o) = realm.restructure_from_audit() {
                println!("episode {e}: restructuring {:?}", o);
            }
        }
        if e % (episodes / 10).max(1) == 0 {
            let m = window.iter().sum::<f64>() / window.len() as f64;
            println!(
                "episode {e:>6}  mean |error| {m:.4}  cohesion {:.3}  energy given {:.2} of {:.0}",
                r.cohesion,
                r.supply.primary + r.supply.secondary,
                realm.cfg.energy_budget
            );
            window.clear();
        }
    }
}
