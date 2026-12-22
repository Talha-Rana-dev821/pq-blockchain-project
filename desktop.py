"""
Desktop front end (Tkinter) for the Post-Quantum Secure Blockchain
Transaction Network.

Tabs:
  1. Wallets        - create a wallet, show its address and balance
  2. Transactions   - fund (faucet) / send / mine, with a run log
  3. Blockchain     - show the shared chain, its validity, and the
                      nullifier (spent-address) set

Built on the same lecture concepts as the CLI demo:
  hashing, Lamport one-time signatures, addresses, blocks, Merkle roots,
  proof-of-work, chained blocks, P2P gossip, longest-chain consensus,
  nullifier-based double-spend prevention, and private-key security.

Run:  python desktop.py
"""

import tkinter as tk
from tkinter import ttk, messagebox

import pq_blockchain as pq


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Post-Quantum Secure Blockchain Transaction Network")
        self.geometry("960x640")

        # Simulated 2-node P2P network ("Alice" and "Bob" nodes).
        self.alice = pq.Node("Alice")
        self.bob = pq.Node("Bob")
        self.alice.add_peer(self.bob)
        self.bob.add_peer(self.alice)
        self.network = [self.alice, self.bob]

        # name -> LamportKey, kept so we can sign with that wallet's key.
        self.wallets = {}

        self.notebook = ttk.Notebook(self)
        self.notebook.add(self.build_wallets_tab(), text="1. Wallets")
        self.notebook.add(self.build_tx_tab(), text="2. Transactions")
        self.notebook.add(self.build_chain_tab(), text="3. Blockchain")
        self.refresh_chain()

    # ------------------------------------------------------------------
    # Consensus / network helpers
    # ------------------------------------------------------------------
    def _sync_all(self):
        """Longest-chain consensus: every node adopts the longest valid chain."""
        longest = max((n.blockchain.chain for n in self.network), key=lambda c: len(c))
        if not pq._chain_is_valid(longest):
            return
        tip_owner = next(n for n in self.network if n.blockchain.chain is longest)
        for n in self.network:
            if n.blockchain.chain is longest:
                continue
            n.adopt_chain(tip_owner.blockchain)

    def _log(self, text):
        self.log.configure(state="normal")
        self.log.insert(tk.END, text + "\n")
        self.log.see(tk.END)
        self.log.configure(state="disabled")

    def _active_node(self):
        return self.alice

    def _owner_node(self, wallet_name):
        return self.alice if wallet_name in self.wallets else None

    # ------------------------------------------------------------------
    # Tab 1: Wallets
    # ------------------------------------------------------------------
    def build_wallets_tab(self):
        frame = ttk.Frame(self.notebook, padding=10)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Create a wallet (Lamport one-time signature key)",
                  font=("Segoe UI", 12, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Each wallet is a quantum-resistant, hash-only key. "
                  "Each address can be used for one transaction only (Lamport OTS).",
                  font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 8))

        row = ttk.Frame(frame)
        row.pack(anchor="w")
        ttk.Label(row, text="Wallet name:").pack(side="left")
        self.name_var = tk.StringVar(value="wallet1")
        ttk.Entry(row, textvariable=self.name_var, width=20).pack(side="left", padx=6)
        ttk.Button(row, text="Create wallet", command=self.create_wallet).pack(side="left")

        self.wallet_list = tk.Listbox(frame, height=6, width=80)
        self.wallet_list.pack(fill="x", pady=10)
        self.wallet_list.bind("<<ListboxSelect>>", self.show_selected_wallet)

        ttk.Label(frame, text="Selected wallet address / details:",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.wallet_info = tk.Text(frame, height=9, width=90)
        self.wallet_info.pack(fill="both", expand=True, pady=4)
        return frame

    def create_wallet(self):
        name = self.name_var.get().strip() or "wallet"
        if name in self.wallets:
            messagebox.showwarning("Wallet exists", f"Wallet '{name}' already exists.")
            return
        key = self._active_node().create_wallet()
        self.wallets[name] = key
        self.refresh_wallet_list()
        names = list(self.wallets)
        self.wallet_list.selection_clear(0, tk.END)
        self.wallet_list.selection_set(names.index(name))
        self.show_selected_wallet(None)

    def refresh_wallet_list(self):
        self.wallet_list.delete(0, tk.END)
        for name in self.wallets:
            self.wallet_list.insert(tk.END, name)

    def show_selected_wallet(self, event=None):
        sel = self.wallet_list.curselection()
        if not sel:
            return
        name = list(self.wallets)[sel[0]]
        key = self.wallets[name]
        addr = key.address()
        bal = self.alice.blockchain.balance_of(addr)
        self.wallet_info.delete("1.0", tk.END)
        self.wallet_info.insert(
            "1.0",
            f"Wallet name : {name}\n"
            f"Address     : {addr}\n"
            f"Balance     : {bal}\n\n"
            f"Key type    : Lamport one-time signature (hash-based, post-quantum)\n"
            f"Private key : kept locally; never leaves the wallet\n"
            f"Note        : this address can be spent only once (nullifier)"
        )

    # ------------------------------------------------------------------
    # Tab 2: Transactions
    # ------------------------------------------------------------------
    def build_tx_tab(self):
        frame = ttk.Frame(self.notebook, padding=10)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Fund / send / mine", font=("Segoe UI", 12, "bold")).pack(anchor="w")

        row1 = ttk.Frame(frame)
        row1.pack(fill="x", pady=4)
        ttk.Label(row1, text="From (wallet):").pack(side="left")
        self.sender_var = tk.StringVar()
        ttk.Combobox(row1, textvariable=self.sender_var, width=20,
                     values=list(self.wallets.keys())).pack(side="left", padx=6)

        row2 = ttk.Frame(frame)
        row2.pack(fill="x", pady=4)
        ttk.Label(row2, text="To (address or wallet):").pack(side="left")
        self.to_var = tk.StringVar()
        ttk.Entry(row2, textvariable=self.to_var, width=60).pack(side="left", padx=6)

        row3 = ttk.Frame(frame)
        row3.pack(fill="x", pady=4)
        ttk.Label(row3, text="Amount:").pack(side="left")
        self.amount_var = tk.StringVar(value="10")
        ttk.Entry(row3, textvariable=self.amount_var, width=10).pack(side="left", padx=6)

        btns = ttk.Frame(frame)
        btns.pack(fill="x", pady=8)
        ttk.Button(btns, text="Fund faucet (100)",
                   command=self.faucet).pack(side="left", padx=4)
        ttk.Button(btns, text="Send",
                   command=self.send).pack(side="left", padx=4)
        ttk.Button(btns, text="Mine block",
                   command=self.mine).pack(side="left", padx=4)

        ttk.Label(frame, text="Activity log:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.log = tk.Text(frame, height=14, width=96)
        self.log.pack(fill="both", expand=True, pady=4)
        self.log.configure(state="disabled")

        ttk.Button(frame, text="Clear log",
                   command=self.clear_log).pack(anchor="w", pady=(4, 0))
        return frame

    def clear_log(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", tk.END)
        self.log.configure(state="disabled")

    def _resolve_to_address(self, name_or_address):
        if name_or_address in self.wallets:
            return self.wallets[name_or_address].address()
        return name_or_address

    def faucet(self):
        sender = self.sender_var.get().strip()
        if sender not in self.wallets:
            messagebox.showinfo("Pick a sender", "Choose a sender wallet first.")
            return
        key = self.wallets[sender]
        addr = key.address()
        if self.alice.blockchain.balance_of(addr) == 0:
            self.alice.fund(addr, 100.0)
            self._log(f"Faucet credited 100 to {addr[:14]}...")
        else:
            self._log(f"Faucet skipped: {addr[:14]}... already funded")
        self._sync_all()
        self.refresh_chain()

    def send(self):
        sender_name = self.sender_var.get().strip()
        to_input = self.to_var.get().strip()
        if sender_name not in self.wallets:
            messagebox.showinfo("Pick sender", "Choose a sender wallet.")
            return
        if not to_input:
            messagebox.showinfo("Missing recipient", "Enter a recipient address or wallet.")
            return
        try:
            amount = float(self.amount_var.get())
        except ValueError:
            messagebox.showerror("Bad amount", "Amount must be a number.")
            return
        if amount <= 0:
            messagebox.showerror("Bad amount", "Amount must be greater than zero.")
            return

        key = self.wallets[sender_name]
        recipient = self._resolve_to_address(to_input)
        node = self._active_node()
        tx = pq.Transaction(sender=key.address(), recipient=recipient, amount=amount)
        tx.sign_transaction(key)
        ok = node.blockchain.add_transaction(tx)
        if ok:
            node.broadcast_tx(tx)
            self._log(f"Signed tx queued: {sender_name} -> {recipient[:14]}... ({amount})")
        else:
            bal = self.alice.blockchain.balance_of(key.address())
            reason = "double-spend / one-time key already used" if key.address() in pq.NULLIFIERS_SPENT else f"insufficient balance (have {bal})"
            self._log(f"SEND REJECTED: {reason}")
        self._sync_all()
        self.refresh_chain()

    def mine(self):
        miner_name = self.sender_var.get().strip()
        if miner_name not in self.wallets:
            messagebox.showinfo("Pick a miner",
                                "Choose a sender wallet to receive the mining reward.")
            return
        miner = self._active_node()
        block = miner.mine(self.wallets[miner_name].address())
        self._sync_all()
        self._log(f"Mined block {block.index} by {miner_name} "
                  f"(reward {pq.MINING_REWARD}, nonce {block.nonce})")
        self.refresh_chain()

    # ------------------------------------------------------------------
    # Tab 3: Blockchain
    # ------------------------------------------------------------------
    def build_chain_tab(self):
        frame = ttk.Frame(self.notebook, padding=10)
        frame.pack(fill="both", expand=True)

        top = ttk.Frame(frame)
        top.pack(fill="x", pady=(0, 6))
        ttk.Label(top, text="Blockchain state", font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Button(top, text="Refresh", command=self.refresh_chain).pack(side="right", padx=4)

        self.valid_var = tk.StringVar()
        ttk.Label(frame, textvariable=self.valid_var,
                  font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=4)

        cols = ("index", "prev_hash", "merkle_root", "nonce", "hash", "txs")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=14)
        headings = {"index": "#", "prev_hash": "Prev hash", "merkle_root": "Merkle root",
                    "nonce": "Nonce", "hash": "Block hash", "txs": "Txs"}
        widths = {"index": 60, "prev_hash": 190, "merkle_root": 190,
                  "nonce": 100, "hash": 190, "txs": 60}
        for c in cols:
            tree.heading(c, text=headings[c])
            tree.column(c, width=widths[c], anchor="center" if c == "index" else "w")
        tree.pack(fill="both", expand=True, pady=4)
        self.tree = tree

        ttk.Label(frame, text="Double-spend / spent addresses (nullifier set):",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 2))
        self.spent_var = tk.StringVar()
        ttk.Label(frame, textvariable=self.spent_var, font=("Consolas", 9)).pack(
            anchor="w", fill="x")
        return frame

    def refresh_chain(self):
        self._sync_all()
        master = self.alice.blockchain
        self.valid_var.set(
            f"Chain valid: {master.is_chain_valid()}   |   Blocks: {len(master.chain)}   |   "
            f"Difficulty: {pq.DIFFICULTY} leading zeros   |   "
            f"Pending txs: {len(master.pending_transactions)}"
        )

        self.tree.delete(*self.tree.get_children())
        for b in master.chain:
            self.tree.insert("", "end", values=(
                b.index, b.previous_hash[:34] + "...", b.merkle_root[:34] + "...",
                b.nonce, b.hash[:34] + "...", len(b.transactions)))

        spent = ", ".join(a[:14] + "..." for a in sorted(pq.NULLIFIERS_SPENT)) or "(empty)"
        self.spent_var.set(spent)


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
