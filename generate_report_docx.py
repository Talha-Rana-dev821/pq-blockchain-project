"""Generate Report.docx from the project report content."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    return h


def add_para(doc, text, bold=False, italic=False, size=None):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    return p


def main():
    doc = Document()

    # Title
    title = doc.add_heading("Report — Post-Quantum Secure Blockchain Transaction Network", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Subtitle info block
    info = doc.add_paragraph()
    info.add_run("CCP Project — Blockchain Technology Course\n").bold = True
    info.add_run("Topic: #12 — Post-Quantum Secure Blockchain Transaction Network\n")
    info.add_run("Category: Digital Trust & AI — Agentic AI, quantum-safe security, blockchain, "
                 "privacy, healthcare and digital identity")

    # 1. Objective
    add_heading(doc, "1. Objective", 1)
    add_para(doc, "Build a simple, working blockchain transaction network that is resistant "
                  "to quantum attacks, using only concepts taught in the Blockchain Technology "
                  "lectures. No external post-quantum libraries (no Kyber/Dilithium) and no "
                  "concepts beyond the lecture material. The project runs end-to-end on a "
                  "standard Python installation and is ready to upload to GitHub.")

    # 2. Why post-quantum
    add_heading(doc, "2. Why Post-Quantum", 1)
    add_para(doc, "A traditional blockchain signs transactions with ECDSA-like elliptic-curve "
                  "signatures. Shor's algorithm on a quantum computer can break ECDSA and "
                  "recover private keys from public keys, allowing an attacker to forge "
                  "transactions and steal funds.")
    add_para(doc, "This project uses Lamport One-Time Signatures, a signature scheme whose "
                  "security rests solely on SHA-256 preimage resistance. Breaking it would "
                  "require reversing SHA-256 — a problem believed to be hard even for quantum "
                  "computers. No elliptic curves, no lattices, no external libraries: pure "
                  "hash-based cryptography drawn from the lectures.")

    # 3. Lecture concepts used (table)
    add_heading(doc, "3. Lecture Concepts Used", 1)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    hdr[0].text = "Concept"
    hdr[1].text = "Source (Lecture)"
    hdr[2].text = "How It Is Used"
    rows = [
        ("Hashing / SHA-256", "Chapter 1 (Hashing); Bitcoin PoW",
         "Addresses, block hashes, Merkle roots"),
        ("Digital signatures", "Bitcoin paper (chain of signatures)",
         "Lamport OTS signs each transaction"),
        ("Address = SHA-256(public key)", "Chapter 5 (keys, addresses, accounts)",
         "Lamport public key hash becomes address"),
        ("Blocks: prev_hash, nonce, timestamp, merkle root, tx list",
         "Chapter 1 (What is a block)", "Block dataclass fields"),
        ("Merkle trees", "Chapter 1 (Hashing; Bitcoin SPV)",
         "compute_merkle_root() per block"),
        ("Proof-of-Work mining", "Bitcoin paper; Chapter 1",
         "proof_of_work() — leading-zero hash"),
        ("Chained blocks / immutability", "Chapter 1 (Structure of a blockchain)",
         "Each block links to previous hash"),
        ("P2P network / nodes", "Chapter 1 (Peer-to-Peer Network)",
         "Node class with peers"),
        ("Consensus / longest chain", "Bitcoin paper; Chapter 1",
         "sync_from() / adopt_chain()"),
        ("Double-spend prevention via nullifiers",
         "Cryptography ZKP lecture (Tornado Cash)",
         "NULLIFIERS_SPENT set; one-time addresses"),
        ("Private-key / endpoint security", "Chapter 12 (Endpoint security)",
         "Keys never leave the wallet; generated at runtime"),
        ("Coinbase / incentive reward", "Bitcoin paper (Incentive)",
         "Miner gets MINING_REWARD per block"),
    ]
    for concept, source, usage in rows:
        cells = table.add_row().cells
        cells[0].text = concept
        cells[1].text = source
        cells[2].text = usage

    # 4. How it works
    add_heading(doc, "4. How It Works", 1)

    add_heading(doc, "4.1 Wallet Creation (Lamport OTS)", 2)
    add_para(doc, "Each wallet gets a private key made of 256 pairs of random 32-byte secrets "
                  "(secrets.token_bytes). The public key is SHA-256 of each secret. The address "
                  "is SHA-256 of the serialized public key — a long hex string different every run.")

    add_heading(doc, "4.2 Signing a Transaction", 2)
    add_para(doc, "To sign, the sender reveals the secret corresponding to each bit of the "
                  "transaction hash. To verify, the receiver hashes each revealed secret and "
                  "checks it matches the public key. Because secrets are revealed, the key is "
                  "one-time use only: reusing an address leaks secrets that let an attacker forge "
                  "signatures. The project enforces this with a nullifier set — once an address "
                  "spends, it is added to NULLIFIERS_SPENT and can never spend again.")

    add_heading(doc, "4.3 Transactions", 2)
    add_para(doc, "A transaction holds sender, recipient, amount, Lamport signature, public key, "
                  "message hash, and tx_id. It is valid only if the address equals SHA-256 of the "
                  "revealed public key, the address is not spent (nullifier check), the signature "
                  "verifies, and the sender's balance covers the amount.")

    add_heading(doc, "4.4 Blocks", 2)
    add_para(doc, "Blocks hold index, previous_hash, timestamp, transaction list, Merkle root, "
                  "nonce, and hash. compute_hash() serializes the block as JSON and applies "
                  "SHA-256. Each block links to the previous block's hash, so changing any "
                  "transaction invalidates every later block's hash — immutability.")

    add_heading(doc, "4.5 Mining (Proof-of-Work)", 2)
    add_para(doc, "proof_of_work() increments the nonce until the block hash starts with "
                  "DIFFICULTY leading zeros (default 4). The miner receives a coinbase reward "
                  "transaction (MINING_REWARD = 50).")

    add_heading(doc, "4.6 Balance Computation", 2)
    add_para(doc, "Balances are derived from the chain itself (UTXO-style): genesis credits plus "
                  "all incoming transactions minus all outgoing transactions. Any node holding "
                  "the full chain can compute any address's balance — no central ledger.")

    add_heading(doc, "4.7 P2P Nodes and Consensus", 2)
    add_para(doc, "Each Node holds a local blockchain and a peer list. New transactions are "
                  "gossiped (broadcast_tx) to all peers. Nodes agree on the longest valid chain "
                  "(adopt_chain / sync_from), so forks resolve to the longest valid chain automatically.")

    # 5. Files
    add_heading(doc, "5. Files", 1)
    table2 = doc.add_table(rows=1, cols=2)
    table2.style = "Light Grid Accent 1"
    table2.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table2.rows[0].cells
    hdr[0].text = "File"
    hdr[1].text = "Purpose"
    for fname, purpose in [
        ("pq_blockchain.py", "Core library: Lamport OTS, Transaction, Block, Blockchain, Node"),
        ("demo.py", "Command-line demonstration (3-node P2P network)"),
        ("desktop.py", "Tkinter desktop GUI (wallets, send/mine, chain view)"),
        ("README.md", "How to run, how to check, how to upload to GitHub"),
        ("Report.md", "This report (markdown version)"),
    ]:
        cells = table2.add_row().cells
        cells[0].text = fname
        cells[1].text = purpose
    add_para(doc, "Requirements: Python 3.8+ standard library only "
                  "(hashlib, json, secrets, time, dataclasses, typing, tkinter). "
                  "No pip install needed. tkinter is included with the official Windows "
                  "Python installer; on Linux you may need python3-tk.", italic=True)

    # 6. Demonstrated behaviour
    add_heading(doc, "6. Demonstrated Behaviour (from demo.py)", 1)
    add_para(doc, "Running python demo.py produces these checks:")
    checks = [
        "Random addresses each run — two wallet addresses printed, different every time (randomness works).",
        "Signed send OK — Alice -> Bob 30 : OK.",
        "Double-spend blocked — Alice -> Bob 30 AGAIN (same one-time key): BLOCKED (nullifier/double-spend).",
        "Mining + balances — after mining, balances update consistently (e.g. Alice 120, Bob 30).",
        "Bob -> Carol 10 : OK — cross-node transaction works after chain sync.",
        "Proof-of-Work — every block hash starts with 0000 (4 leading zeros).",
        "Tamper detection — changing a transaction makes Chain valid: False.",
        "Self-healing — re-mining the tampered block restores Chain valid: True.",
        "Consensus — Carol adopts Alice's longest valid chain: Carol chain valid: True.",
    ]
    for c in checks:
        add_bullet(doc, c)
    add_para(doc, "If all of these appear, the project works: signatures verify, double-spend is "
                  "blocked, tampering is detected, mining/PoW works, balances are consistent, and "
                  "consensus sync works.")

    # 7. Limitations
    add_heading(doc, "7. Limitations", 1)
    add_para(doc, "This is a simple CCP project, not production software:")
    limits = [
        "One-time addresses only: each address can spend once (Lamport property), enforced by the nullifier set.",
        "Single shared mempool in the demo; real P2P networks validate and propagate transactions more carefully.",
        "Genesis credits (faucet) instead of real token issuance; funds are credited by a node for demo purposes.",
        "Simplest fork resolution: a node adopts any longer valid chain from a peer without finding a common ancestor.",
        "No network layer: peers are in-process objects, not real TCP sockets.",
    ]
    for l in limits:
        add_bullet(doc, l)
    add_para(doc, "These limitations are deliberate: the constraint was to use only lecture "
                  "concepts and keep the project simple enough to understand and present.")

    # 8. Conclusion
    add_heading(doc, "8. Conclusion", 1)
    add_para(doc, "This project delivers a post-quantum secure blockchain transaction network "
                  "built entirely from lecture-taught concepts: SHA-256 hashing, Lamport "
                  "one-time signatures, addresses, blocks, Merkle roots, proof-of-work mining, "
                  "chained immutability, P2P nodes, longest-chain consensus, and nullifier-based "
                  "double-spend prevention. It runs on standard Python with no external "
                  "dependencies, includes a command-line demo and a Tkinter desktop front end, "
                  "and is ready to upload to GitHub as a complete CCP submission.")

    doc.save("Report.docx")
    print("Report.docx created successfully")


if __name__ == "__main__":
    main()
