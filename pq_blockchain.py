"""
Post-Quantum Secure Blockchain Transaction Network
==================================================
A simple CCP project built ONLY on concepts taught in the Blockchain Technology
lectures (your zip: Chapter 1, Chapter 2, Chapter 5, Chapter 12, Cryptography,
ZKP/Tornado Cash, Bitcoin paper).

Lecture concepts used:
  - Hashing / SHA-256                              (Chapter 1: Hashing; Bitcoin PoW)
  - Digital signatures                             (Bitcoin paper: chain of signatures)
  - Addresses = SHA-256(public key)                (Chapter 5: keys, address, accounts)
  - Blocks: prev_hash, nonce, timestamp, merkle root, tx list  (Chapter 1: What is a block)
  - Merkle trees                                   (Chapter 1: Hashing; Bitcoin SPV)
  - Proof-of-Work mining                           (Bitcoin paper; Chapter 1)
  - Chained blocks / immutability                  (Chapter 1: Structure of a Blockchain)
  - P2P network / nodes                            (Chapter 1: Peer-to-Peer Network)
  - Consensus / longest chain                      (Bitcoin paper; Chapter 1)
  - Double-spend prevention via nullifiers         (Cryptography ZKP lecture: Tornado Cash)
  - Private-key security / endpoint security       (Chapter 12: Endpoint security)

POST-QUANTUM ELEMENT (lecture-pure):
  - Lamport One-Time Signature (OTS): a signature scheme whose security rests ONLY
    on hash-function preimage resistance, making it resistant to quantum attacks
    (unlike ECDSA, which Shor's algorithm breaks). Built purely from SHA-256 --
    no external PQC libraries, no concepts beyond your lectures.
"""

import hashlib
import json
import secrets
import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set

# ---------------------------------------------------------------------------
# Configuration (tunable, all from lecture concepts)
# ---------------------------------------------------------------------------
DIFFICULTY = 4          # leading "0" bits required for Proof-of-Work hash
MINING_REWARD = 50.0    # reward for the miner (Bitcoin paper: Incentive)
NULLIFIERS_SPENT: Set[str] = set()  # one-time-use spent addresses (nullifier set)


# ---------------------------------------------------------------------------
# Cryptography: Lamport One-Time Signature (hash-based, post-quantum)
# ---------------------------------------------------------------------------
def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _chain_is_valid(chain: List["Block"]) -> bool:
    """Validate a full chain: hashes, links, and PoW (Bitcoin paper)."""
    for i in range(1, len(chain)):
        cur, prev = chain[i], chain[i - 1]
        if cur.hash != cur.compute_hash():
            return False
        if cur.previous_hash != prev.hash:
            return False
        if not cur.hash.startswith("0" * DIFFICULTY):
            return False
    return True


def random_secret() -> bytes:
    return secrets.token_bytes(32)


class LamportKey:
    """
    Lamport one-time signature key pair.

    Private key: 256 pairs of random secrets (one for bit 0, one for bit 1).
    Public key:  SHA-256 of each secret.
    To sign: reveal the secret corresponding to each bit of the message hash.
    To verify: hash each revealed secret and check it matches the public key.

    Security rests solely on SHA-256 preimage resistance -> post-quantum secure.
    One-time: revealing secrets for one message allows forging signatures on
    others, so each address must be used only once (enforced via nullifiers).
    """

    def __init__(self, n_bits: int = 256):
        self.n_bits = n_bits
        self.private_key: List[List[bytes]] = [
            [random_secret(), random_secret()] for _ in range(n_bits)
        ]
        self.public_key: List[List[str]] = [
            [sha256_hex(s[0]), sha256_hex(s[1])] for s in self.private_key
        ]

    def address(self) -> str:
        """Blockchain address = SHA-256 of the serialized public key."""
        pk_serialized = json.dumps(self.public_key, sort_keys=True).encode()
        return sha256_hex(pk_serialized)

    def sign(self, message_hash: str) -> List[str]:
        """Reveal secrets for each bit of the message hash (hex)."""
        bits = bin(int(message_hash, 16))[2:].zfill(self.n_bits)
        return [self.private_key[i][int(b)].hex() for i, b in enumerate(bits)]

    @staticmethod
    def verify(message_hash: str, signature: List[str],
               public_key: List[List[str]]) -> bool:
        bits = bin(int(message_hash, 16))[2:].zfill(len(public_key))
        if len(signature) != len(public_key):
            return False
        for i, b in enumerate(bits):
            if sha256_hex(bytes.fromhex(signature[i])) != public_key[i][int(b)]:
                return False
        return True


# ---------------------------------------------------------------------------
# Transaction
# ---------------------------------------------------------------------------
@dataclass
class Transaction:
    sender: str            # address (empty string for coinbase/mining reward)
    recipient: str         # address
    amount: float
    signature: List[str] = field(default_factory=list)
    public_key: Optional[List[List[str]]] = None
    message_hash: Optional[str] = None
    tx_id: str = ""

    def __post_init__(self):
        if not self.tx_id:
            self.tx_id = self.compute_id()

    def compute_id(self) -> str:
        content = f"{self.sender}{self.recipient}{self.amount}{self.message_hash or ''}"
        return sha256_hex(content.encode())

    def sign_transaction(self, lamport_key: LamportKey):
        """Sign this transaction with a Lamport key (one-time use)."""
        content = f"{self.sender}{self.recipient}{self.amount}".encode()
        self.message_hash = sha256_hex(content)
        self.signature = lamport_key.sign(self.message_hash)
        self.public_key = lamport_key.public_key

    def is_valid(self, check_nullifier: bool = True) -> bool:
        # Coinbase reward transactions have no sender/signature.
        if self.sender == "":
            return True
        if not self.signature or self.public_key is None or not self.message_hash:
            return False
        # Address must equal SHA-256 of the revealed public key.
        pk_serialized = json.dumps(self.public_key, sort_keys=True).encode()
        if sha256_hex(pk_serialized) != self.sender:
            return False
        # Nullifier / double-spend: an address may only spend once (one-time key).
        # Mempool re-validation skips this because add_transaction already
        # recorded the spend; a re-check here would reject every fresh tx.
        if check_nullifier and self.sender in NULLIFIERS_SPENT:
            return False
        return LamportKey.verify(self.message_hash, self.signature, self.public_key)

    def mark_spent(self):
        """Nullifier: mark this address as spent so it cannot be reused."""
        NULLIFIERS_SPENT.add(self.sender)

    def to_dict(self) -> dict:
        return {
            "tx_id": self.tx_id,
            "sender": self.sender,
            "recipient": self.recipient,
            "amount": self.amount,
            "signature": self.signature,
            "public_key": self.public_key,
            "message_hash": self.message_hash,
        }


# ---------------------------------------------------------------------------
# Blockchain
# ---------------------------------------------------------------------------
@dataclass
class Block:
    index: int
    previous_hash: str
    timestamp: float
    transactions: List[dict]
    merkle_root: str
    nonce: int
    hash: str = ""

    def compute_hash(self) -> str:
        block_string = json.dumps({
            "index": self.index,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "merkle_root": self.merkle_root,
            "nonce": self.nonce,
        }, sort_keys=True).encode()
        return sha256_hex(block_string)


class Blockchain:
    """
    Simple chained blockchain. Each block header references the previous block's
    hash (immutability) and includes a Merkle root of its transactions.
    """

    def __init__(self):
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.genesis_credits: Dict[str, float] = {}
        self.nodes: Set[str] = set()
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis = Block(
            index=0,
            previous_hash="0",
            timestamp=time.time(),
            transactions=[],
            merkle_root=self.compute_merkle_root([]),
            nonce=0,
        )
        genesis.hash = genesis.compute_hash()
        self.chain.append(genesis)

    @staticmethod
    def compute_merkle_root(txs: List[dict]) -> str:
        """Merkle root from transaction hashes (Chapter 1: Hashing / Merkle trees)."""
        if not txs:
            return sha256_hex(b"")
        layer = [sha256_hex(json.dumps(t, sort_keys=True).encode()) for t in txs]
        while len(layer) > 1:
            nxt = []
            for i in range(0, len(layer), 2):
                left = layer[i]
                right = layer[i + 1] if i + 1 < len(layer) else layer[i]
                nxt.append(sha256_hex((left + right).encode()))
            layer = nxt
        return layer[0]

    def last_block(self) -> Block:
        return self.chain[-1]

    def proof_of_work(self, block: Block) -> int:
        """
        Proof-of-Work: increment nonce until block hash starts with DIFFICULTY
        zero bits (Bitcoin paper / Chapter 1).
        """
        block.nonce = 0
        computed = block.compute_hash()
        while not computed.startswith("0" * DIFFICULTY):
            block.nonce += 1
            computed = block.compute_hash()
        return block.nonce

    def add_transaction(self, tx: Transaction) -> bool:
        if not tx.is_valid():
            return False
        if self.balance_of(tx.sender) < tx.amount:
            return False
        self.pending_transactions.append(tx)
        tx.mark_spent()  # one-time-use nullifier
        return True

    def balance_of(self, address: str) -> float:
        """Compute a balance from the chain itself (UTXO-style accounting),
        so any node holding the full chain can compute any address's balance."""
        balance = self.genesis_credits.get(address, 0.0)
        for block in self.chain:
            for tx in block.transactions:
                if tx["recipient"] == address:
                    balance += tx["amount"]
                if tx["sender"] == address and tx["sender"] != "":
                    balance -= tx["amount"]
        return balance

    def _ready_transactions(self) -> List["Transaction"]:
        """Pending transactions that are still valid for this chain: not yet
        mined, correctly signed, and funded at their current balance.
        Nullifier checks are skipped: the spend is already recorded when the
        tx entered the mempool, so re-checking it would drop every tx."""
        mined_ids = {tx["tx_id"] for block in self.chain for tx in block.transactions}
        ready = []
        for tx in self.pending_transactions:
            if tx.tx_id in mined_ids:
                continue
            if not tx.is_valid(check_nullifier=False):
                continue
            if self.balance_of(tx.sender) < tx.amount:
                continue
            ready.append(tx)
        return ready

    def mine_block(self, miner_address: str) -> Block:
        # Coinbase reward (Bitcoin paper: Incentive / first tx in block).
        reward_tx = Transaction(sender="", recipient=miner_address,
                                amount=MINING_REWARD)
        reward_tx.tx_id = sha256_hex(f"coinbase{time.time()}".encode())

        ready = self._ready_transactions()
        tx_dicts = [reward_tx.to_dict()] + [t.to_dict() for t in ready]

        block = Block(
            index=len(self.chain),
            previous_hash=self.last_block().hash,
            timestamp=time.time(),
            transactions=tx_dicts,
            merkle_root=self.compute_merkle_root(tx_dicts),
            nonce=0,
        )
        self.proof_of_work(block)
        block.hash = block.compute_hash()
        self.chain.append(block)
        self.pending_transactions = []
        return block

    def is_chain_valid(self) -> bool:
        if not self.chain:
            return False
        genesis = self.chain[0]
        if genesis.previous_hash != "0" or genesis.hash != genesis.compute_hash():
            return False
        return _chain_is_valid(self.chain)


# ---------------------------------------------------------------------------
# P2P Node (simulated network of nodes)
# ---------------------------------------------------------------------------
class Node:
    """
    A network node holding a local blockchain. Nodes connect peer-to-peer
    (Chapter 1: Peer-to-Peer Network) and agree on the longest valid chain
    (Bitcoin paper / Chapter 1: Consensus).
    """

    def __init__(self, node_id: str):
        self.node_id = node_id
        self.blockchain = Blockchain()
        self.peers: List["Node"] = []

    def add_peer(self, peer: "Node"):
        self.peers.append(peer)

    def create_wallet(self) -> LamportKey:
        return LamportKey()

    def fund(self, address: str, amount: float):
        """Credit an address (e.g., genesis distribution / faucet)."""
        self.blockchain.genesis_credits[address] = \
            self.blockchain.genesis_credits.get(address, 0.0) + amount

    def send(self, sender_key: LamportKey, recipient: str, amount: float) -> bool:
        tx = Transaction(sender=sender_key.address(), recipient=recipient,
                         amount=amount)
        tx.sign_transaction(sender_key)
        return self.blockchain.add_transaction(tx)

    def mine(self, miner_address: str) -> Block:
        block = self.blockchain.mine_block(miner_address)
        self.broadcast_block(block)
        return block

    def broadcast_block(self, block: Block):
        for peer in self.peers:
            peer.receive_block(block)

    def receive_block(self, block: Block):
        """Accept a block that extends our chain (P2P gossip)."""
        last = self.blockchain.chain[-1]
        if block.index == len(self.blockchain.chain) and block.previous_hash == last.hash:
            self.blockchain.chain.append(block)

    def adopt_chain(self, peer_blockchain: "Blockchain") -> bool:
        """Longest-chain consensus: replace our chain with a longer valid one
        from a peer, including that peer's initial allocations and pending
        transactions, so every node agrees on balances and mempool."""
        peer = peer_blockchain.chain
        if len(peer) <= len(self.blockchain.chain) or not _chain_is_valid(peer):
            return False
        self.blockchain.chain = list(peer)
        self.blockchain.genesis_credits = dict(peer_blockchain.genesis_credits)
        mined_ids = {tx["tx_id"] for block in peer for tx in block.transactions}
        mine_ids = {tx.tx_id for tx in self.blockchain.pending_transactions}
        for tx in peer_blockchain.pending_transactions:
            if tx.tx_id not in mined_ids and tx.tx_id not in mine_ids:
                self.blockchain.pending_transactions.append(tx)
        return True

    def broadcast_tx(self, tx: "Transaction") -> None:
        """Gossip a new transaction to all connected peers (P2P network)."""
        for peer in self.peers:
            if tx.tx_id not in {t.tx_id for t in peer.blockchain.pending_transactions}:
                peer.blockchain.pending_transactions.append(tx)

