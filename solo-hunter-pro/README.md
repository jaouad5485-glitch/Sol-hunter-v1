# Solo Hunter Pro: Hybrid HFT Sniper Bot

## Overview
This bot uses a **Hybrid Architecture** to maximize speed and decision quality on the Solana blockchain.

### 1. Fast-Path (Rust Engine) - `/rust_engine`
- **Role**: High-speed data ingestion.
- **Technology**: Rust, Tokio, Quinn (QUIC), ZeroMQ.
- **Function**: Listens to the Solana Shredstream, parses packets at the wire level for new Liquidity Pools, and broadcasts signals via ZMQ.
- **Build**: `cd rust_engine && cargo build --release`

### 2. Smart-Path (Python Controller) - `/python_controller`
- **Role**: Strategy, Analysis, and Execution.
- **Technology**: Python 12, Asyncio, ZMQ Subscriber.
- **Function**: Receives signals from Rust, runs pre-trade simulations to detect honeypots, and executes atomic trades via Jito Bundles.
- **Run**: `python python_controller/core/main.py`

## Features
- **Shredstream Sub-ms Detection**: Bypasses traditional RPC latency.
- **Jito Bundle Execution**: Anti-MEV and priority landing.
- **Pre-flight Simulation**: Probabilistic safety checks before spending SOL.
- **AI Session Analysis**: Gemini 1.5 Pro analyzes logs for strategy optimization.

## Configuration
Update `/config/settings.yaml` (or `.env`) with:
- `SHREDSTREAM_URL`: Your validator's shredstream IP/Port.
- `RPC_URL`: Backup Solana RPC.
- `PRIVATE_KEY`: Your trading wallet key.
- `JITO_TIP`: Amount in SOL for bundle priority.
