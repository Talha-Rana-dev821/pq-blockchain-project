# Report — Post-Quantum Secure Blockchain Transaction Network

CCP Project — Blockchain Technology course
Topic: #12 — Post-Quantum Secure Blockchain Transaction Network
Category: Digital Trust & AI — Agentic AI, quantum-safe security, blockchain,
privacy, healthcare and digital identity.

---

## 1. Objective

Build a **simple, working blockchain transaction network** that is resistant to
quantum attacks, using **only concepts taught in the Blockchain Technology
lectures**. No external post-quantum libraries (no Kyber/Dilithium) and no
concepts beyond the lecture material. The project must run end-to-end on a
standard Python installation and must be easy to upload to GitHub.

---

## 2. Why post-quantum

A traditional blockchain signs transactions with ECDSA-like elliptic-curve
signatures. Shor's algorithm on a quantum computer can break ECDSA and recover
private keys from public keys, allowing an attacker to forge transactions and
steal funds.

This project uses **Lamport One-Time Signatures**, a signature scheme whose
security rests **solely on SHA-256 preimage resistance**. Breaking it would
require reversing SHA-256 — a problem believed to be hard even for quantum
computers (Grover's algorithm only halves the security level, which is still
secure at 256 bits). No elliptic curves, no lattices, no external libraries:
pure hash-based cryptography drawn from the lectures' hashing/cryptography
chapters.

---

## 3. Lecture concepts used

| Concept | Where it comes from | How it is used |
|---|---|---|
| Hashing / SHA-256 | Chapter 1 (Hashing); Bitcoin PoW | Addresses, block hashes, Merkle roots |
| Digital signatures | Bitcoin paper (chain of signatures) | Lamport OTS signs each transaction |
| Address = SHA-256(public key) | Chapter 5 (keys, addresses, accounts) | Lamport public key hash becomes address |
| Blocks: prev_hash, nonce, timestamp, merkle root, tx list | Chapter 1 (What is a block) | `Block` dataclass fields |
| Merkle trees | Chapter 1 (Hashing; Bitcoin SPV) | `compute_merkle_root()` per block |
| Proof-of-Work mining | Bitcoin paper; Chapter 1 | `proof_of_work()` — leading-zero hash |
| Chained blocks / immutability | Chapter 1 (Structure of a blockchain) | Each block links to previous hash |
| P2P network / nodes | Chapter 1 (Peer-to-Peer Network) | `Node` class with `peers` |
| Consensus / longest chain | Bitcoin paper; Chapter 1 | `sync_from()` / `adopt_chain()` |
| Double-spend prevention via nullifiers | Cryptography ZKP lecture (Tornado Cash) | `NULLIFIERS_SPENT` set; one-time addresses |
| Private-key / endpoint security | Chapter 12 (Endpoint security) | Keys never leave the wallet; generated at runtime |
| Coinbase / incentive reward | Bitcoin paper (Incentive) | Miner gets `MINING_REWARD` per block |

---

## 4. How it works

### 4.1 Wallet creation (Lamport OTS)
Each wallet gets a private key made of **256 pairs of random 32-byte secrets**
(`secrets.token_bytes`). The public key is SHA-256 of each secret. The **address**
is SHA-256 of the serialized public key — a long hex string different every run.

### 4.2 Signing a transaction
To sign, the sender reveals the secret corresponding to each bit of the
transaction hash. To verify, the receiver hashes each revealed secret and
checks it matches the public key. Because the secrets are revealed, the key is
**one-time use only**: reusing an address leaks secrets that let an attacker
forge signatures. The project enforces this with a **nullifier set** — once an
address spends, it is added to `NULLIFIERS_SPENT` and can never spend again.

### 4.3 Transactions
A transaction holds sender, recipient, amount, Lamport signature, public key,
message hash, and tx_id. It is valid only if the address equals SHA-256 of the
revealed public key, the address is not spent (nullifier check), the signature
verifies, and the sender's balance (computed from the chain) covers the amount.

### 4.4 Blocks
Blocks hold index, previous_hash, timestamp, transaction list, Merkle root,
nonce, and hash. `compute_hash()` serializes the block as JSON and applies
SHA-256. Each block links to the previous block's hash, so changing any
transaction invalidates every later block's hash — immutability.

### 4.5 Mining (Proof-of-Work)
`proof_of_work()` increments the nonce until the block hash starts with
`DIFFICULTY` leading zeros (default `4`). The miner receives a coinbase reward
transaction (`MINING_REWARD = 50`).

### 4.6 Balance computation
Balances are derived **from the chain itself** (UTXO-style): genesis credits plus
all incoming transactions minus all outgoing transactions. Any node holding the
full chain can compute any address's balance — no central ledger.

### 4.7 P2P nodes and consensus
Each `Node` holds a local blockchain and a peer list. New transactions are
gossiped (`broadcast_tx`) to all peers. Nodes agree on the **longest valid
chain** (`adopt_chain` / `sync_from`), so forks resolve to the longest valid
chain automatically.

---

## 5. Files

| File | Purpose |
|---|---|
| `pq_blockchain.py` | Core library: Lamport OTS, Transaction, Block, Blockchain, Node |
| `demo.py` | Command-line demonstration (3-node P2P network) |
| `desktop.py` | Tkinter desktop GUI (wallets, send/mine, chain view) |
| `README.md` | How to run, how to check, how to upload to GitHub |
| `Report.md` | This report |

Requirements: **Python 3.8+ standard library only** (`hashlib`, `json`,
`secrets`, `time`, `dataclasses`, `typing`, `tkinter`). No `pip install`
needed. `tkinter` is included with the official Windows Python installer; on
Linux you may need `python3-tk`.

---

## 6. Demonstrated behaviour (from `demo.py`)

Running `python demo.py` produces these checks:

1. **Random addresses each run** — two wallet addresses printed, different every
   time (randomness works).
2. **Signed send OK** — `Alice -> Bob 30 : OK`.
3. **Double-spend blocked** — `Alice -> Bob 30 AGAIN (same one-time key):
   BLOCKED (nullifier/double-spend)`.
4. **Mining + balances** — after mining, balances update consistently
   (e.g. Alice 120, Bob 30).
5. **Bob -> Carol 10 : OK** — cross-node transaction works after chain sync.
6. **Proof-of-Work** — every block hash starts with `0000` (4 leading zeros).
7. **Tamper detection** — changing a transaction makes `Chain valid: False`.
8. **Self-healing** — re-mining the tampered block restores `Chain valid: True`.
9. **Consensus** — Carol adopts Alice's longest valid chain: `Carol chain valid: True`.

If all of these appear, the project works: signatures verify, double-spend is
blocked, tampering is detected, mining/PoW works, balances are consistent, and
consensus sync works.

---

## 7. Limitations (and why they exist)

This is a **simple CCP project**, not production software:

- **One-time addresses only**: each address can spend once (Lamport property),
  enforced by the nullifier set. A wallet for repeated spending would need key
  rotation — beyond lecture scope.
- **Single shared mempool** in the demo; real P2P networks validate and
  propagate transactions more carefully.
- **Genesis credits (faucet)** instead of a real token issuance; funds are
  credited by a node for demo purposes.
- **Simplest fork resolution**: a node adopts any longer valid chain from a
  peer without finding a common ancestor (sufficient for this demo).
- **No network layer**: peers are in-process objects, not real TCP sockets.

These limitations are deliberate: the constraint was to use only lecture
concepts and keep the project simple enough to understand and present.

---

## 8. Conclusion

This project delivers a **post-quantum secure blockchain transaction network**
built entirely from lecture-taught concepts: SHA-256 hashing, Lamport
one-time signatures, addresses, blocks, Merkle roots, proof-of-work mining,
chained immutability, P2P nodes, longest-chain consensus, and nullifier-based
double-spend prevention. It runs on standard Python with no external
dependencies, includes a command-line demo and a Tkinter desktop front end, and
is ready to upload to GitHub as a complete CCP submission.
