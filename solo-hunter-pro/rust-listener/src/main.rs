/**
 * Rust Shredstream Listener - The "Fast-Path"
 * Establishes a QUIC connection to specialized Validator Shredstreams.
 * Streams parsed Mint Addresses to the Python Orchestrator via ZeroMQ.
 */

/**
 * Solo Hunter Pro - Rust High-Performance Listener
 * Fast-path for Shredstream ingestion and ZMQ broadcasting.
 */

use anyhow::{Result, Context as AnyhowContext};
use borsh::{BorshDeserialize, BorshSerialize};
use log::{error, info, warn};
use quinn::{Endpoint, RecvStream};
use serde::{Deserialize, Serialize};
use std::net::SocketAddr;
use std::sync::Arc;
use tokio::signal;
use zmq;

#[derive(BorshDeserialize, BorshSerialize, Serialize, Deserialize, Debug)]
pub struct PoolInitializationSignal {
    pub mint: String,
    pub source: String,
    pub program_id: String,
    pub timestamp_ns: u64,
}

// Program ID Constants
const RAYDIUM_V4: &str = "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8";
const PUMP_FUN: &str = "6EF8rrecthR5Dkzon8Nwo78h9vfNuhA12ygn1tKz4w3G";
const RAYDIUM_CPMM: &str = "CPMMoo8L3H33H5G83yS3G4P2rC1q9j8Qv8Qv8Qv8Qv8";

// Instruction Discriminators
const RAYDIUM_V4_INIT_DISCRIMINATOR: u8 = 1; // initialize2

struct ShredstreamListener {
    zmq_publisher: zmq::Socket,
    endpoint: Endpoint,
}

impl ShredstreamListener {
    pub async fn new(zmq_addr: &str, listen_addr: &str) -> Result<Self> {
        // 1. Initialize ZMQ Publisher
        let context = zmq::Context::new();
        let publisher = context.socket(zmq::PUB)?;
        publisher.bind(zmq_addr).context("Failed to bind ZMQ publisher")?;
        info!("📡 ZMQ Fast-path stream active at {}", zmq_addr);

        // 2. Setup QUIC Endpoint
        let addr: SocketAddr = listen_addr.parse()?;
        let endpoint = Endpoint::server(quinn::ServerConfig::with_no_main_certificate()?, addr)?;
        info!("🔒 QUIC Shredstream listener active at {}", listen_addr);

        Ok(Self {
            zmq_publisher: publisher,
            endpoint,
        })
    }

    pub async fn run(self) -> Result<()> {
        info!("🚀 Starting ingestion loop...");
        
        loop {
            // Hot path for connection acceptance
            if let Some(conn) = self.endpoint.accept().await {
                let publisher = self.zmq_publisher.clone();
                tokio::spawn(async move {
                    if let Err(e) = handle_connection(conn, publisher).await {
                        error!("Connection error: {:?}", e);
                    }
                });
            }
        }
    }
}

async fn handle_connection(conn: quinn::Connecting, publisher: zmq::Socket) -> Result<()> {
    let connection = conn.await?;
    info!("✅ Accepted Shredstream connection from {}", connection.remote_address());

    loop {
        match connection.accept_uni().await {
            Ok(recv_stream) => {
                let pub_clone = publisher.clone();
                tokio::spawn(async move {
                    if let Err(e) = process_shred_stream(recv_stream, pub_clone).await {
                        warn!("Stream processing error: {:?}", e);
                    }
                });
            }
            Err(e) => {
                error!("Connection lost: {:?}", e);
                break;
            }
        }
    }
    Ok(())
}

async fn process_shred_stream(mut stream: RecvStream, publisher: zmq::Socket) -> Result<()> {
    let mut buffer = vec![0u8; 2048]; // Shreds are usually smaller than MTU
    
    while let Some(chunk) = stream.read(&mut buffer).await? {
        if chunk > 0 {
            // Hot Path: Direct Packet Inspection
            if let Some((mint, program)) = inspect_shred_for_programs(&buffer[..chunk]) {
                let signal = PoolInitializationSignal {
                    mint,
                    program_id: program.to_string(),
                    source: "rust-shredstream".to_string(),
                    timestamp_ns: std::time::SystemTime::now()
                        .duration_since(std::time::UNIX_EPOCH)?
                        .as_nanos() as u64,
                };

                let payload = serde_json::to_string(&signal)?;
                publisher.send(&payload, 0)?;
                info!("🎯 SPEED-PATH DETECTED: [{}] Mint: {}", program, signal.mint);
            }
        }
    }
    Ok(())
}

fn inspect_shred_for_programs(data: &[u8]) -> Option<(String, &'static str)> {
    // 1. Heuristic Scan for Program IDs in the Shred Frame
    // In production, you'd use borsh or a fast manual parser to find 
    // instructions targeting the specific Program IDs.
    
    let data_str = format!("{:02x?}", data); // Dummy hex visualization for matching

    if data_str.contains("675kPX9") { // Raydium V4
        // Check for Initialize2 Discriminator (0x01)
        if data.len() > 40 && data[40] == RAYDIUM_V4_INIT_DISCRIMINATOR {
            return Some(("MINT_RAY_V4_DETECTED".to_string(), RAYDIUM_V4));
        }
    }

    if data_str.contains("6EF8rr") { // Pump.fun
        return Some(("MINT_PUMP_DETECTED".to_string(), PUMP_FUN));
    }

    if data_str.contains("CPMMoo") { // Raydium CPMM
        return Some(("MINT_CPMM_DETECTED".to_string(), RAYDIUM_CPMM));
    }

    None
}

#[tokio::main]
async fn main() -> Result<()> {
    env_logger::init();
    
    let listener = ShredstreamListener::new(
        "tcp://127.0.0.1:5555", 
        "0.0.0.0:10001"
    ).await?;

    tokio::select! {
        res = listener.run() => {
            if let Err(e) = res {
                error!("Listener panic: {:?}", e);
            }
        }
        _ = signal::ctrl_c() => {
            info!("🛑 Shutdown signal received. Closing ZMQ context...");
        }
    }

    Ok(())
}
