//! Ed25519 vs CRYSTALS-Dilithium (ML-DSA-65 / dilithium3) benchmarks.
//! Exports CSV under experiments/results/ for paper reproducibility.

use ed25519_dalek::{Signer, SigningKey, Verifier};
use pqcrypto_dilithium::dilithium3;
use pqcrypto_traits::sign::{DetachedSignature, PublicKey};
use rand::rngs::StdRng;
use rand::{RngCore, SeedableRng};
use rayon::prelude::*;
use serde::Serialize;
use std::fs::{self, File};
use std::io::Write;
use std::path::PathBuf;
use std::time::Instant;

const SEED: u64 = 0x5047_4321_534F_4C41; // "PQC!SOLA"
const WARMUP_ITER: u32 = 1_000;
const MEASURE_ITER: u32 = 10_000;
const BATCH_SIZES: [usize; 5] = [1, 8, 32, 64, 128];
const THREAD_COUNTS: [usize; 4] = [1, 2, 4, 8];

#[derive(Serialize)]
struct PlatformSummary {
    cpu_note: String,
    os: String,
    seed: u64,
    warmup_iter: u32,
    measure_iter: u32,
    ed25519_signature_bytes: usize,
    dilithium3_signature_bytes: usize,
    dilithium3_public_key_bytes: usize,
}

fn results_dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("..")
        .join("results")
}

fn write_summary(summary: &PlatformSummary) -> std::io::Result<()> {
    let dir = results_dir();
    fs::create_dir_all(&dir)?;
    let path = dir.join("summary.json");
    let json = serde_json::to_string_pretty(summary)?;
    fs::write(path, json)?;
    Ok(())
}

fn percentile(sorted: &[f64], p: f64) -> f64 {
    if sorted.is_empty() {
        return 0.0;
    }
    let idx = ((sorted.len() as f64 - 1.0) * p).round() as usize;
    sorted[idx.min(sorted.len() - 1)]
}

fn stats_us(samples: &[f64]) -> (f64, f64, f64, f64) {
    let n = samples.len() as f64;
    let mean = samples.iter().sum::<f64>() / n;
    let mut sorted = samples.to_vec();
    sorted.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let median = percentile(&sorted, 0.5);
    let p95 = percentile(&sorted, 0.95);
    let variance = samples.iter().map(|x| (x - mean).powi(2)).sum::<f64>() / n;
    (mean, median, p95, variance.sqrt())
}

struct Ed25519Fixture {
    verifying_key: ed25519_dalek::VerifyingKey,
    signature: ed25519_dalek::Signature,
    message: Vec<u8>,
}

impl Ed25519Fixture {
    fn new(rng: &mut StdRng) -> Self {
        let mut secret_bytes = [0u8; 32];
        rng.fill_bytes(&mut secret_bytes);
        let signing_key = SigningKey::from_bytes(&secret_bytes);
        let message: Vec<u8> = (0..256).map(|_| rng.next_u32() as u8).collect();
        let signature = signing_key.sign(&message);
        Self {
            verifying_key: signing_key.verifying_key(),
            signature,
            message,
        }
    }

    fn verify(&self) -> bool {
        self.verifying_key
            .verify(&self.message, &self.signature)
            .is_ok()
    }
}

struct Dilithium3Fixture {
    public_key: pqcrypto_dilithium::dilithium3::PublicKey,
    detached: pqcrypto_dilithium::dilithium3::DetachedSignature,
    message: Vec<u8>,
}

impl Dilithium3Fixture {
    fn new(rng: &mut StdRng) -> Self {
        let (pk, sk) = dilithium3::keypair();
        let message: Vec<u8> = (0..256).map(|_| rng.next_u32() as u8).collect();
        let detached = dilithium3::detached_sign(&message, &sk);
        let _ = rng.next_u64();
        Self {
            public_key: pk,
            detached,
            message,
        }
    }

    fn verify(&self) -> bool {
        dilithium3::verify_detached_signature(&self.detached, &self.message, &self.public_key).is_ok()
    }
}

fn run_suffix() -> String {
    std::env::var("PQC_RUN_ID")
        .ok()
        .filter(|s| !s.is_empty())
        .map(|id| format!("_run{}", id))
        .unwrap_or_default()
}

fn bench_single_verify() -> std::io::Result<()> {
    let mut rng = StdRng::seed_from_u64(seed_for_run(SEED));
    let ed = Ed25519Fixture::new(&mut rng);
    let dil = Dilithium3Fixture::new(&mut rng);
    assert!(ed.verify());
    assert!(dil.verify());

    for _ in 0..WARMUP_ITER {
        let _ = ed.verify();
        let _ = dil.verify();
    }

    let mut ed_samples = Vec::with_capacity(MEASURE_ITER as usize);
    let mut dil_samples = Vec::with_capacity(MEASURE_ITER as usize);

    for _ in 0..MEASURE_ITER {
        let t0 = Instant::now();
        let ok = ed.verify();
        assert!(ok);
        ed_samples.push(t0.elapsed().as_secs_f64() * 1e6);

        let t1 = Instant::now();
        let ok = dil.verify();
        assert!(ok);
        dil_samples.push(t1.elapsed().as_secs_f64() * 1e6);
    }

    let dir = results_dir();
    fs::create_dir_all(&dir)?;
    let path = dir.join(format!("latency_single{}.csv", run_suffix()));
    let mut f = File::create(path)?;
    writeln!(f, "scheme,mean_us,median_us,p95_us,std_us,samples")?;

    for (name, samples) in [("Ed25519", &ed_samples), ("Dilithium3", &dil_samples)] {
        let (mean, median, p95, std) = stats_us(samples);
        writeln!(
            f,
            "{},{:.3},{:.3},{:.3},{:.3},{}",
            name, mean, median, p95, std, samples.len()
        )?;
    }

    // Raw samples for histogram plotting (subsample if huge)
    let hist_path = dir.join(format!("latency_samples{}.csv", run_suffix()));
    let mut hf = File::create(hist_path)?;
    writeln!(hf, "scheme,sample_us")?;
    let step = (ed_samples.len() / 2000).max(1);
    for (i, v) in ed_samples.iter().enumerate().filter(|(i, _)| i % step == 0) {
        writeln!(hf, "Ed25519,{:.3}", v)?;
        if i < dil_samples.len() {
            writeln!(hf, "Dilithium3,{:.3}", dil_samples[i])?;
        }
    }
    for (i, v) in dil_samples.iter().enumerate().filter(|(i, _)| i % step == 0) {
        if i >= ed_samples.len() {
            writeln!(hf, "Dilithium3,{:.3}", v)?;
        }
    }

    Ok(())
}

fn bench_batch_throughput() -> std::io::Result<()> {
    let dir = results_dir();
    fs::create_dir_all(&dir)?;
    let suffix = run_suffix();
    let path = dir.join(format!("throughput_batch{}.csv", suffix));
    let mut f = File::create(&path)?;
    writeln!(
        f,
        "scheme,threads,batch_size,verifications_per_sec,tps_index_pct,duration_sec"
    )?;

    let mut rng = StdRng::seed_from_u64(seed_for_run(SEED).wrapping_add(1));

    let ed_fixtures: Vec<Ed25519Fixture> = (0..512)
        .map(|_| Ed25519Fixture::new(&mut rng))
        .collect();
    let dil_fixtures: Vec<Dilithium3Fixture> = (0..512)
        .map(|_| Dilithium3Fixture::new(&mut rng))
        .collect();

    let mut ed_baseline_vps = 0.0_f64;

    for &threads in &THREAD_COUNTS {
        let pool = rayon::ThreadPoolBuilder::new()
            .num_threads(threads)
            .build()
            .expect("thread pool");

        for &batch_size in &BATCH_SIZES {
            let ed_batch: Vec<_> = ed_fixtures.iter().take(batch_size).cloned().collect();
            let dil_batch: Vec<_> = dil_fixtures.iter().take(batch_size).cloned().collect();

            // Warmup
            pool.install(|| {
                for _ in 0..50 {
                    ed_batch.par_iter().for_each(|fx| {
                        assert!(fx.verify());
                    });
                }
            });

            let reps = (10_000 / batch_size).max(10);
            let t0 = Instant::now();
            pool.install(|| {
                for _ in 0..reps {
                    ed_batch.par_iter().for_each(|fx| {
                        assert!(fx.verify());
                    });
                }
            });
            let elapsed = t0.elapsed().as_secs_f64();
            let total_verifications = (reps * batch_size) as f64;
            let ed_vps = total_verifications / elapsed;

            if threads == 8 && batch_size == 64 {
                ed_baseline_vps = ed_vps;
            }

            let tps_index = if ed_baseline_vps > 0.0 {
                100.0 * ed_vps / ed_baseline_vps
            } else {
                100.0
            };

            writeln!(
                f,
                "Ed25519,{},{},{:.2},{:.2},{:.4}",
                threads, batch_size, ed_vps, tps_index, elapsed
            )?;

            pool.install(|| {
                for _ in 0..10 {
                    dil_batch.par_iter().for_each(|fx| {
                        assert!(fx.verify());
                    });
                }
            });

            let reps_dil = (2_000 / batch_size).max(5);
            let t1 = Instant::now();
            pool.install(|| {
                for _ in 0..reps_dil {
                    dil_batch.par_iter().for_each(|fx| {
                        assert!(fx.verify());
                    });
                }
            });
            let elapsed_dil = t1.elapsed().as_secs_f64();
            let total_dil = (reps_dil * batch_size) as f64;
            let dil_vps = total_dil / elapsed_dil;
            let dil_index = if ed_baseline_vps > 0.0 {
                100.0 * dil_vps / ed_baseline_vps
            } else {
                0.0
            };

            writeln!(
                f,
                "Dilithium3,{},{},{:.2},{:.2},{:.4}",
                threads, batch_size, dil_vps, dil_index, elapsed_dil
            )?;
        }
    }

    // Relative Ed25519 vs Dilithium at each config
    let rel_path = dir.join(format!("tps_relative{}.csv", suffix));
    let mut rf = File::create(&rel_path)?;
    writeln!(
        rf,
        "threads,batch_size,ed25519_vps,dilithium3_vps,relative_tps_index_pct"
    )?;

    let content = std::fs::read_to_string(&path)?;
    let mut map: std::collections::HashMap<(usize, usize), (f64, f64)> = std::collections::HashMap::new();
    for line in content.lines().skip(1) {
        let cols: Vec<_> = line.split(',').collect();
        if cols.len() < 4 {
            continue;
        }
        let scheme = cols[0];
        let threads: usize = cols[1].parse().unwrap_or(0);
        let batch: usize = cols[2].parse().unwrap_or(0);
        let vps: f64 = cols[3].parse().unwrap_or(0.0);
        let entry = map.entry((threads, batch)).or_insert((0.0, 0.0));
        if scheme == "Ed25519" {
            entry.0 = vps;
        } else {
            entry.1 = vps;
        }
    }
    for ((threads, batch), (ed, dil)) in map {
        let rel = if ed > 0.0 { 100.0 * dil / ed } else { 0.0 };
        writeln!(
            rf,
            "{},{},{:.2},{:.2},{:.2}",
            threads, batch, ed, dil, rel
        )?;
    }

    Ok(())
}

// Clone helpers for parallel batches
impl Clone for Ed25519Fixture {
    fn clone(&self) -> Self {
        Self {
            verifying_key: self.verifying_key,
            signature: self.signature,
            message: self.message.clone(),
        }
    }
}

impl Clone for Dilithium3Fixture {
    fn clone(&self) -> Self {
        Self {
            public_key: self.public_key.clone(),
            detached: self.detached.clone(),
            message: self.message.clone(),
        }
    }
}

fn seed_for_run(base: u64) -> u64 {
    if let Ok(id) = std::env::var("PQC_RUN_ID") {
        if let Ok(n) = id.parse::<u64>() {
            return base.wrapping_add(n.wrapping_mul(0x9E37_79B9));
        }
    }
    base
}

fn main() -> std::io::Result<()> {
    let run_seed = seed_for_run(SEED);
    let mut rng = StdRng::seed_from_u64(run_seed);
    let (_pk, _sk) = dilithium3::keypair();
    let sig = dilithium3::detached_sign(b"probe", &_sk);
    let ed_sk = SigningKey::from_bytes(&{
        let mut b = [0u8; 32];
        rng.fill_bytes(&mut b);
        b
    });

    let summary = PlatformSummary {
        cpu_note: "Intel Core i7-8550U (client-class, AVX2)".into(),
        os: std::env::consts::OS.into(),
        seed: run_seed,
        warmup_iter: WARMUP_ITER,
        measure_iter: MEASURE_ITER,
        ed25519_signature_bytes: ed_sk.sign(b"x").to_bytes().len(),
        dilithium3_signature_bytes: sig.as_bytes().len(),
        dilithium3_public_key_bytes: _pk.as_bytes().len(),
    };

    println!("pqc-bench: writing to {:?}", results_dir());
    write_summary(&summary)?;
    bench_single_verify()?;
    bench_batch_throughput()?;

    // Canonical copies for run 1 (or single run)
    if std::env::var("PQC_RUN_ID").unwrap_or_default().is_empty()
        || std::env::var("PQC_RUN_ID").as_deref() == Ok("1")
    {
        let dir = results_dir();
        for pair in [
            ("latency_single", "csv"),
            ("latency_samples", "csv"),
            ("throughput_batch", "csv"),
            ("tps_relative", "csv"),
        ] {
            let sfx = run_suffix();
            let from = dir.join(format!("{}{}.{}", pair.0, sfx, pair.1));
            let to = dir.join(format!("{}.{}", pair.0, pair.1));
            if from.exists() {
                let _ = fs::copy(&from, &to);
            }
        }
    }

    println!("Done. See experiments/results/*.csv");
    Ok(())
}
