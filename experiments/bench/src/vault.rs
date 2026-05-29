//! Off-chain Quantum-Resistant Vault prototype (Dilithium3).

use pqcrypto_dilithium::dilithium3;
use pqcrypto_traits::sign::{DetachedSignature, PublicKey, SecretKey};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::PathBuf;
use std::time::Instant;

#[derive(Serialize, Deserialize, Debug, Clone)]
struct VaultState {
    version: u32,
    vault_id: String,
    owner_public_key_hex: String,
    balance_commitment_hex: String,
    balance_amount: u64,
    last_updated_unix: u64,
}

#[derive(Serialize, Deserialize)]
struct VaultEvent {
    action: String,
    amount: u64,
    signature_hex: String,
    success: bool,
    latency_us: u128,
}

fn results_dir() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("..")
        .join("results")
}

fn state_path() -> PathBuf {
    results_dir().join("vault_state.json")
}

fn secret_path() -> PathBuf {
    results_dir().join("vault_secret.hex")
}

fn events_path() -> PathBuf {
    results_dir().join("vault_events.jsonl")
}

fn log_event(event: &VaultEvent) -> std::io::Result<()> {
    fs::create_dir_all(results_dir())?;
    let line = serde_json::to_string(event)?;
    let mut f = OpenOptions::new()
        .create(true)
        .append(true)
        .open(events_path())?;
    writeln!(f, "{}", line)?;
    Ok(())
}

fn load_state() -> std::io::Result<VaultState> {
    let s = fs::read_to_string(state_path())?;
    Ok(serde_json::from_str(&s)?)
}

fn save_state(state: &VaultState) -> std::io::Result<()> {
    fs::write(state_path(), serde_json::to_string_pretty(state)?)
}

fn load_sk() -> std::io::Result<dilithium3::SecretKey> {
    let sk_bytes = hex::decode(fs::read_to_string(secret_path())?.trim())
        .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidData, e))?;
    dilithium3::SecretKey::from_bytes(&sk_bytes)
        .map_err(|_| std::io::Error::new(std::io::ErrorKind::InvalidData, "bad secret key"))
}

fn load_pk(state: &VaultState) -> std::io::Result<dilithium3::PublicKey> {
    let pk_bytes = hex::decode(&state.owner_public_key_hex)
        .map_err(|e| std::io::Error::new(std::io::ErrorKind::InvalidData, e))?;
    dilithium3::PublicKey::from_bytes(&pk_bytes)
        .map_err(|_| std::io::Error::new(std::io::ErrorKind::InvalidData, "bad pk"))
}

fn sign_and_verify(action: &str, amount: u64, state: &VaultState) -> std::io::Result<VaultEvent> {
    let msg = format!("{}:{}:{}", action, state.vault_id, amount);
    let sk = load_sk()?;
    let t0 = Instant::now();
    let sig = dilithium3::detached_sign(msg.as_bytes(), &sk);
    let sign_us = t0.elapsed().as_micros();
    let pk = load_pk(state)?;
    let t1 = Instant::now();
    let ok = dilithium3::verify_detached_signature(&sig, msg.as_bytes(), &pk).is_ok();
    let verify_us = t1.elapsed().as_micros();
    Ok(VaultEvent {
        action: action.into(),
        amount,
        signature_hex: hex::encode(sig.as_bytes()),
        success: ok,
        latency_us: sign_us + verify_us,
    })
}

fn main() -> std::io::Result<()> {
    let args: Vec<String> = std::env::args().collect();
    let cmd = args.get(1).map(|s| s.as_str()).unwrap_or("init");

    match cmd {
        "init" => {
            let _ = fs::remove_file(events_path());
            let (pk, sk) = dilithium3::keypair();
            let vault_id = hex::encode(Sha256::digest(pk.as_bytes()).get(..8).unwrap_or(&[]));
            let state = VaultState {
                version: 1,
                vault_id: vault_id.clone(),
                owner_public_key_hex: hex::encode(pk.as_bytes()),
                balance_commitment_hex: hex::encode(Sha256::digest(b"vault:balance:0")),
                balance_amount: 0,
                last_updated_unix: 0,
            };
            fs::create_dir_all(results_dir())?;
            save_state(&state)?;
            fs::write(secret_path(), hex::encode(sk.as_bytes()))?;
            println!("Vault initialized: id={}", vault_id);
            Ok(())
        }
        "deposit" => {
            let amount: u64 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(100);
            let mut state = load_state()?;
            let event = sign_and_verify("deposit", amount, &state)?;
            if event.success {
                state.balance_amount = state.balance_amount.saturating_add(amount);
                let bal = format!("vault:balance:{}", state.balance_amount);
                state.balance_commitment_hex = hex::encode(Sha256::digest(bal.as_bytes()));
                state.last_updated_unix += 1;
                save_state(&state)?;
            }
            log_event(&event)?;
            println!("{}", serde_json::to_string_pretty(&event)?);
            Ok(())
        }
        "withdraw" => {
            let amount: u64 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(50);
            let mut state = load_state()?;
            let mut event = sign_and_verify("withdraw", amount, &state)?;
            if event.success && state.balance_amount >= amount {
                state.balance_amount -= amount;
                let bal = format!("vault:balance:{}", state.balance_amount);
                state.balance_commitment_hex = hex::encode(Sha256::digest(bal.as_bytes()));
                state.last_updated_unix += 1;
                save_state(&state)?;
            } else if event.success {
                event.success = false;
            }
            log_event(&event)?;
            println!("{}", serde_json::to_string_pretty(&event)?);
            Ok(())
        }
        "verify-fail" => {
            let state = load_state()?;
            let sk = load_sk()?;
            let bad_msg = b"forged-message";
            let sig = dilithium3::detached_sign(bad_msg, &sk);
            let pk = load_pk(&state)?;
            let ok = dilithium3::verify_detached_signature(&sig, b"deposit:x:1", &pk).is_ok();
            let event = VaultEvent {
                action: "verify-fail".into(),
                amount: 0,
                signature_hex: hex::encode(sig.as_bytes()),
                success: !ok,
                latency_us: 0,
            };
            log_event(&event)?;
            println!("{}", serde_json::to_string_pretty(&event)?);
            Ok(())
        }
        _ => {
            eprintln!("Usage: pqc-vault [init|deposit|withdraw|verify-fail] [amount]");
            Ok(())
        }
    }
}
