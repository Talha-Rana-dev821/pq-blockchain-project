# How to Run and Check This Project

## Prerequisites
- Python 3.8+ (from python.org; the standard Windows installer includes Tkinter).
- No pip installs are required — the code uses only the standard library
  (`hashlib`, `json`, `secrets`, `time`, `dataclasses`, `typing`, `tkinter`).
- No external post-quantum libraries (everything is pure SHA-256 / lectures only).

## Files
- `pq_blockchain.py` — core logic (Lamport crypto, transactions, blocks,
  blockchain, nodes).
- `demo.py` — runs the full command-line demonstration.
- `desktop.py` — Tkinter desktop GUI (wallets, send/mine, chain view).
- `Report.md` — this project's report (objective, lecture mapping, how it works,
  demonstrated behaviour, limitations).
- No `requirements.txt` needed; no dependencies beyond the standard library.

## Run the demo
```
cd path\to\pq-blockchain-project
python demo.py
```
If `python` is not recognized, use `py demo.py` (Windows launcher) or the full
path to python.exe.

## What you should see (the checks that matter)
1. Two wallet addresses printed, each a long SHA-256 hex string (different every
   run — randomness works).
2. `Alice -> Bob 30 : OK`
3. `Alice -> Bob 30 AGAIN (same one-time key): BLOCKED (nullifier/double-spend)`
4. After mining, balances updated (e.g. Alice 120, Bob 30 at the relevant points).
5. `Bob -> Carol 10 : OK`
6. Chain blocks all show hashes starting with `0000` (proof-of-work satisfied).
7. `Chain valid after tamper? False (expect False)`
8. `Re-mined block 1 (PoW redone) -> chain valid: True (expect True)`
9. `Carol chain valid: True`
10. Ends with `Demo complete.`

If all of those appear, the project works: signatures verify, double-spend is
blocked, tampering is detected, and consensus sync works.

## Run the desktop GUI
```
cd path\to\pq-blockchain-project
python desktop.py
```
Tabs:
1. **Wallets** — create a Lamport-key wallet, view its address and balance.
2. **Transactions** — fund from faucet (100), send to an address/wallet, mine a
   block, and watch the activity log.
3. **Blockchain** — view the shared chain, its validity flag, block details, and
   the nullifier (spent-address) set.

*Note:* the GUI cannot be visually verified in a headless/CI environment
(no `DISPLAY`), but it loads and constructs without errors on this machine.

## Quick manual experiments
- Run `demo.py` twice: addresses should differ each time (random keys).
- Change `DIFFICULTY` in `pq_blockchain.py` to `2` (faster) or `6` (slower) and
  re-run to see PoW cost change.
- Try sending an amount larger than the balance; the send should fail
  (insufficient balance).
- Alter a transaction and re-run the tamper logic to confirm validity flips to False.

## Common issues
- `python` not recognized -> use `py`, or reinstall Python with "Add python.exe
  to PATH".
- Slow run -> lower `DIFFICULTY`.
- `ModuleNotFoundError` -> you are running from a different folder; `cd` into the
  project folder first.
- Linux: missing Tkinter -> install `python3-tk` (needed for `desktop.py` only;
  `demo.py` works without it).

## Uploading to GitHub
```
git init
git add .
git commit -m "Post-quantum secure blockchain transaction network"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo>.git
git push -u origin main
```
Suggested `.gitignore` (already present):
```
__pycache__/
*.pyc
.venv/
venv/
.env
```
Notes: keys are generated at runtime with `secrets.token_bytes`, so no private
keys need committing; do not add hardcoded key material. The lecture zip should
not be uploaded — only the project source files and these documents.
https://drive.google.com/file/d/1SR-2vCjnVd_Yoa0PLOfs6bseoioh_33N/view?usp=sharing
https://drive.google.com/file/d/1SR-2vCjnVd_Yoa0PLOfs6bseoioh_33N/view?usp=sharing
## Project Demonstration Video

[Watch Project Demo – Post-Quantum Secure Blockchain Transaction Network](https://drive.google.com/file/d/1SR-2vCjnVd_Yoa0PLOfs6bseoioh_33N/view?usp=sharing)
