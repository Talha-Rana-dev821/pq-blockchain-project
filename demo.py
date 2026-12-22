"""
Demo: Post-Quantum Secure Blockchain Transaction Network

Runs a small 3-node P2P network, creates wallets using Lamport
(hash-based, post-quantum) one-time signatures, sends transactions,
mines blocks, and demonstrates:
  * double-spend / nullifier protection (one-time address use)
  * tamper detection (immutability via chained hashes)
  * P2P gossip of new transactions
  * longest-chain consensus across nodes
"""

from pq_blockchain import Node, DIFFICULTY, _chain_is_valid


def print_balances(nodes, label, master):
    print(f"\n=== {label} ===")
    addrs = set(master.blockchain.genesis_credits.keys())
    for block in master.blockchain.chain:
        for tx in block.transactions:
            addrs.add(tx["recipient"])
            if tx["sender"] != "":
                addrs.add(tx["sender"])
    for a in sorted(addrs):
        bal = master.blockchain.balance_of(a)
        if bal != 0:
            print(f"  {a[:14]}... balance = {bal}")
    print(f"  Difficulty = {DIFFICULTY} leading zeros | Blocks = {len(master.blockchain.chain)}")


def main():
    # --- Build a 3-node P2P network ---
    alice_node = Node("Alice")
    bob_node = Node("Bob")
    carol_node = Node("Carol")
    for a, b in [(alice_node, bob_node), (alice_node, carol_node), (bob_node, carol_node)]:
        a.add_peer(b)
    nodes = [alice_node, bob_node, carol_node]

    def sync_all():
        """Consensus: every node adopts the longest valid chain."""
        longest = max((n.blockchain.chain for n in nodes), key=lambda c: len(c))
        if not _chain_is_valid(longest):
            return
        tip_owner = next(n for n in nodes if n.blockchain.chain is longest)
        for n in nodes:
            if n.blockchain.chain is longest:
                continue
            n.adopt_chain(tip_owner.blockchain)

    # --- Alice creates two quantum-safe wallets (Lamport OTS) ---
    alice_wallet_1 = alice_node.create_wallet()
    alice_wallet_2 = alice_node.create_wallet()
    addr_a1 = alice_wallet_1.address()

    print("Alice wallet 1:", addr_a1)
    print("Note: each address derives from a Lamport one-time key pair")
    print("      (hash-based -> post-quantum secure; usable once)")

    # --- Fund Alice's first wallet (genesis/faucet) ---
    alice_node.fund(addr_a1, 100.0)
    sync_all()
    print(f"\nFunded {addr_a1[:12]}... with 100")

    # --- Alice sends 30 to Bob ---
    bob_wallet = bob_node.create_wallet()
    addr_b = bob_wallet.address()
    ok = alice_node.send(alice_wallet_1, addr_b, 30.0)
    # P2P gossip: the signed tx is forwarded to the other nodes.
    tx = alice_node.blockchain.pending_transactions[-1]
    alice_node.broadcast_tx(tx)
    print(f"\nAlice -> Bob 30 : {'OK' if ok else 'FAILED'}")
    sync_all()
    print_balances(nodes, "Balances after Alice->Bob", alice_node)

    # --- Attempt double-spend with the SAME wallet (should FAIL) ---
    ok2 = alice_node.send(alice_wallet_1, addr_b, 30.0)
    print(f"\nAlice -> Bob 30 AGAIN (same one-time key): "
          f"{'OK' if ok2 else 'BLOCKED (nullifier/double-spend)'}")

    # --- Mine a block (Alice rewards herself with MINING_REWARD) ---
    alice_node.mine(addr_a1)
    sync_all()
    print(f"\nMined block {len(alice_node.blockchain.chain)-1} by Alice")
    print_balances(nodes, "Balances after mining", alice_node)

    # --- Bob sends 10 to Carol ---
    carol_wallet = carol_node.create_wallet()
    addr_c = carol_wallet.address()
    ok3 = bob_node.send(bob_wallet, addr_c, 10.0)
    tx3 = bob_node.blockchain.pending_transactions[-1]
    bob_node.broadcast_tx(tx3)
    print(f"\nBob -> Carol 10 : {'OK' if ok3 else 'FAILED'}")
    bob_node.mine(addr_b)
    sync_all()
    print(f"\nMined block {len(alice_node.blockchain.chain)-1} by Bob")
    print_balances(nodes, "Balances after Bob->Carol + mining", alice_node)

    # --- Show the shared chain ---
    print("\n=== Shared chain ===")
    for b in alice_node.blockchain.chain:
        print(f"  Block {b.index} | prev={b.previous_hash[:12]}... | "
              f"merkle={b.merkle_root[:12]}... | nonce={b.nonce} | "
              f"hash={b.hash[:16]}... | txs={len(b.transactions)}")

    # --- Tamper detection: modify a transaction in Alice's chain, then re-check ---
    print("\n=== Tamper test ===")
    original_amount = alice_node.blockchain.chain[1].transactions[0]["amount"]
    alice_node.blockchain.chain[1].transactions[0]["amount"] = 999999
    print("Tampered block 1 transaction amount to 999999")
    print("Chain valid after tamper?", alice_node.blockchain.is_chain_valid(),
          "(expect False)")
    # Restore and re-mine: the block hash must be recomputed and its Proof-of-Work
    # redone before the chain can be valid again (this is the immutability cost).
    alice_node.blockchain.chain[1].transactions[0]["amount"] = original_amount
    alice_node.blockchain.chain[1].nonce = 0
    alice_node.blockchain.chain[1].hash = ""
    alice_node.blockchain.proof_of_work(alice_node.blockchain.chain[1])
    alice_node.blockchain.chain[1].hash = alice_node.blockchain.chain[1].compute_hash()
    print("Re-mined block 1 (PoW redone) -> chain valid:",
          alice_node.blockchain.is_chain_valid(), "(expect True)")

    # --- Consensus: Carol syncs from Alice (longest valid chain wins) ---
    print("\n=== Consensus (longest chain) ===")
    print("Carol chain length before sync:", len(carol_node.blockchain.chain))
    carol_node.adopt_chain(alice_node.blockchain)
    print("Carol chain length after sync :", len(carol_node.blockchain.chain))
    print("Carol chain valid:", carol_node.blockchain.is_chain_valid())

    print("\nDemo complete.")


if __name__ == "__main__":
    main()
