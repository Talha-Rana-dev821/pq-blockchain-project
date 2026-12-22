#!/usr/bin/env python
"""
Professional PDF Report — Post-Quantum Secure Blockchain Transaction Network
Student: Muhammad Talha Rana | Roll: 02-235232-005
Rewritten in an academic, human, flowing-prose style. No lecture-comparison tables.
"""
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import (
    SimpleDocTemplate, BaseDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, Frame, PageTemplate, NextPageTemplate, Flowable,
    Image,
)

# ─── Palette (all solid colors only — no alpha) ───
NAVY        = HexColor("#0B1D3A")
DEEP_NAVY   = HexColor("#142C52")   # lighter solid box on cover
DARK_BLUE   = HexColor("#1A3C6E")
MID_BLUE    = HexColor("#2E6DA4")
LIGHT_BLUE  = HexColor("#D6EAF8")
ACCENT      = HexColor("#E67E22")
ACCENT_L    = HexColor("#FDEBD0")
LIGHT_GREY  = HexColor("#F2F3F4")
MED_GREY    = HexColor("#D5D8DC")
DARK_GREY   = HexColor("#5D6D7E")
TEXT_DARK   = HexColor("#1B2A3A")
TEXT_MED    = HexColor("#34495E")

PAGE_W, PAGE_H = A4
LM = RM = 2.4 * cm
TM = BM = 2.2 * cm
CONTENT_W = PAGE_W - LM - RM

# ─── Page furniture ───
def content_page(canvas_obj, doc):
    canvas_obj.saveState()
    # Header
    if doc.page > 1:
        canvas_obj.setFont("Helvetica-Bold", 7)
        canvas_obj.setFillColor(MID_BLUE)
        canvas_obj.drawString(LM, PAGE_H - TM + 7 * mm, "BLOCKCHAIN TECHNOLOGY  —  CCP PROJECT")
        canvas_obj.drawRightString(PAGE_W - RM, PAGE_H - TM + 7 * mm,
                                   "Muhammad Talha Rana  |  02-235232-005")
    # Footer
    canvas_obj.setStrokeColor(MED_GREY)
    canvas_obj.setLineWidth(0.5)
    canvas_obj.line(LM, BM - 9 * mm, PAGE_W - RM, BM - 9 * mm)
    canvas_obj.setFont("Helvetica", 8)
    canvas_obj.setFillColor(DARK_GREY)
    canvas_obj.drawString(LM, BM - 15 * mm,
                          "Post-Quantum Secure Blockchain Transaction Network")
    canvas_obj.drawRightString(PAGE_W - RM, BM - 15 * mm, f"Page {doc.page}")
    canvas_obj.restoreState()

def cover_page(canvas_obj, doc):
    canvas_obj.saveState()
    # Full-page navy
    canvas_obj.setFillColor(NAVY)
    canvas_obj.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    # Top accent band
    canvas_obj.setFillColor(ACCENT)
    canvas_obj.rect(0, PAGE_H - 8 * mm, PAGE_W, 8 * mm, fill=1, stroke=0)
    # Bottom accent band
    canvas_obj.rect(0, 0, PAGE_W, 8 * mm, fill=1, stroke=0)

    cx = PAGE_W / 2

    # Course line
    canvas_obj.setFont("Helvetica-Bold", 11)
    canvas_obj.setFillColor(HexColor("#90CAF9"))
    canvas_obj.drawCentredString(cx, PAGE_H - 5.2 * cm,
                                 "CCP PROJECT  —  BLOCKCHAIN TECHNOLOGY COURSE")
    # Thin rule under course line
    canvas_obj.setStrokeColor(MID_BLUE)
    canvas_obj.setLineWidth(0.8)
    canvas_obj.line(cx - 6 * cm, PAGE_H - 5.8 * cm, cx + 6 * cm, PAGE_H - 5.8 * cm)

    # Title
    canvas_obj.setFont("Helvetica-Bold", 30)
    canvas_obj.setFillColor(white)
    canvas_obj.drawCentredString(cx, PAGE_H - 8.6 * cm, "Post-Quantum Secure")
    canvas_obj.drawCentredString(cx, PAGE_H - 10.0 * cm, "Blockchain Transaction Network")

    # Tagline
    canvas_obj.setFont("Helvetica-Oblique", 11)
    canvas_obj.setFillColor(HexColor("#BBDEFB"))
    canvas_obj.drawCentredString(cx, PAGE_H - 11.6 * cm,
                                 "A quantum-resistant ledger built on nothing more stubborn than SHA-256")

    # Student details box (solid lighter navy)
    box_w, box_h = 10.5 * cm, 5.2 * cm
    bx, by = (cx - box_w / 2), PAGE_H - 19.8 * cm
    canvas_obj.setFillColor(DEEP_NAVY)
    canvas_obj.roundRect(bx, by, box_w, box_h, 5 * mm, fill=1, stroke=0)
    canvas_obj.setStrokeColor(ACCENT)
    canvas_obj.setLineWidth(1)
    canvas_obj.roundRect(bx, by, box_w, box_h, 5 * mm, fill=0, stroke=1)

    canvas_obj.setFont("Helvetica-Bold", 10)
    canvas_obj.setFillColor(ACCENT)
    canvas_obj.drawCentredString(cx, by + box_h - 0.9 * cm, "STUDENT")
    canvas_obj.setFont("Helvetica-Bold", 15)
    canvas_obj.setFillColor(white)
    canvas_obj.drawCentredString(cx, by + box_h - 2.1 * cm, "Muhammad Talha Rana")
    canvas_obj.setFont("Helvetica", 11)
    canvas_obj.setFillColor(HexColor("#BBDEFB"))
    canvas_obj.drawCentredString(cx, by + box_h - 3.2 * cm, "Roll No:  02-235232-005")
    canvas_obj.drawCentredString(cx, by + 0.6 * cm,
                                 datetime.now().strftime("%B %d, %Y"))

    # Category / topic line
    canvas_obj.setFont("Helvetica", 10.5)
    canvas_obj.setFillColor(HexColor("#90CAF9"))
    canvas_obj.drawCentredString(cx, 3.6 * cm,
                                 "Category: Digital Trust & AI   •   Topic #12   •   2026 Cohort")
    canvas_obj.restoreState()

# ─── Small indented command block ───
class CmdBlock(Flowable):
    def __init__(self, text):
        Flowable.__init__(self)
        self.lines = text.strip().split("\n")
        self._h = len(self.lines) * 11 + 10

    def wrap(self, w, h):
        return (CONTENT_W, self._h)

    def draw(self):
        c = self.canv
        c.setFillColor(LIGHT_GREY)
        c.roundRect(0, 0, CONTENT_W, self._h, 3 * mm, fill=1, stroke=0)
        c.setFillColor(ACCENT)
        c.rect(0, 0, 1.5 * mm, self._h, fill=1, stroke=0)
        c.setFont("Courier", 9)
        c.setFillColor(TEXT_DARK)
        y = self._h - 9
        for line in self.lines:
            c.drawString(6 * mm, y, line)
            y -= 11

# ─── Styles ───
def build_styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle("P1", fontSize=15, leading=20, textColor=NAVY,
                         fontName="Helvetica-Bold", spaceBefore=20, spaceAfter=4))
    s.add(ParagraphStyle("P1rule", fontSize=8, spaceAfter=0))
    s.add(ParagraphStyle("P2", fontSize=12.5, leading=16, textColor=DARK_BLUE,
                         fontName="Helvetica-Bold", spaceBefore=12, spaceAfter=5))
    s.add(ParagraphStyle("Body", fontSize=10.5, leading=15.5, textColor=TEXT_DARK,
                         fontName="Helvetica", alignment=TA_JUSTIFY, spaceAfter=7))
    s.add(ParagraphStyle("BodyFirst", fontSize=10.5, leading=15.5, textColor=TEXT_DARK,
                         fontName="Helvetica", alignment=TA_JUSTIFY, spaceAfter=7,
                         firstLineIndent=0))
    s.add(ParagraphStyle("Bul", fontSize=10.5, leading=15, textColor=TEXT_DARK,
                         fontName="Helvetica", leftIndent=20, bulletIndent=8,
                         spaceAfter=4))
    s.add(ParagraphStyle("Quote", fontSize=10.5, leading=15.5, textColor=TEXT_MED,
                         fontName="Helvetica-Oblique", alignment=TA_JUSTIFY,
                         leftIndent=18, rightIndent=18, spaceBefore=4, spaceAfter=10))
    s.add(ParagraphStyle("TblH", fontSize=9.5, leading=12, textColor=white,
                         fontName="Helvetica-Bold", alignment=TA_CENTER))
    s.add(ParagraphStyle("TblC", fontSize=9, leading=12.5, textColor=TEXT_DARK,
                         fontName="Helvetica"))
    s.add(ParagraphStyle("Cap", fontSize=8.5, leading=11, textColor=DARK_GREY,
                         fontName="Helvetica-Oblique", alignment=TA_CENTER,
                         spaceBefore=4, spaceAfter=14))
    return s

def table_style(t, col_widths, header_bg=NAVY):
    t.colWidths = col_widths
    t.repeatRows = 1
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("FONTSIZE", (0, 1), (-1, -1), 9.5),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, LIGHT_GREY]),
        ("GRID", (0, 0), (-1, -1), 0.4, MED_GREY),
        ("LINEBELOW", (0, 0), (-1, 0), 1.4, DARK_BLUE),
    ]))
    return t

# ─── The report ───
def build_report_pdf(output_path="Report.pdf"):
    doc = BaseDocTemplate(
        output_path, pagesize=A4,
        leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
        title="Post-Quantum Secure Blockchain Transaction Network — CCP Report",
        author="Muhammad Talha Rana (02-235232-005)",
        subject="Blockchain Technology — CCP Project",
        keywords="blockchain, post-quantum, lamport, sha-256, ccp",
    )
    doc.addPageTemplates([
        PageTemplate(id="Cover",
                     frames=[Frame(LM, BM, CONTENT_W, PAGE_H - TM - BM, id="c")],
                     onPage=cover_page),
        PageTemplate(id="Content",
                     frames=[Frame(LM, BM, CONTENT_W, PAGE_H - TM - BM, id="m")],
                     onPage=content_page),
    ])

    st = build_styles()
    story = []
    P = lambda style, text: Paragraph(text, st[style])
    bullet = lambda text: Paragraph(f"•&nbsp;&nbsp;{text}", st["Bul"])

    def section(num, title, page_break=False):
        if page_break:
            story.append(PageBreak())
        story.append(P("P1", f"{num}.&nbsp;&nbsp;{title}"))
        story.append(HRFlowable(width="100%", thickness=1.4, color=MID_BLUE,
                                 spaceBefore=0, spaceAfter=10))

    def subsec(title):
        story.append(P("P2", title))

    def body(text):
        story.append(P("Body", text))

    def cmd(text):
        story.append(Spacer(1, 2))
        story.append(CmdBlock(text))
        story.append(Spacer(1, 6))

    # ── Cover (page 1 is drawn entirely by onPage) ──
    story.append(Spacer(1, 1))
    story.append(NextPageTemplate("Content"))
    story.append(PageBreak())

    # ══ 1 ═══════════════════════════════════════════════════
    section(1, "Introduction")
    body(
        "Every blockchain we have studied in this course rests on a quiet assumption: that the "
        "signatures chaining one transaction to the next will stay unforgeable. For the moment "
        "that is a safe bet. But the assumption is time-limited — a sufficiently large quantum "
        "computer running Shor's algorithm would be able to walk straight from a public key to "
        "its private key, turning today's signatures into tomorrow's open doors. This project "
        "asks a simple question: what would a working transaction network look like if it had "
        "to survive that day?"
    )
    body(
        "The answer it offers is deliberately humble. Instead of importing heavyweight "
        "lattice-based schemes, the network is built from a single primitive — the SHA-256 hash "
        "function — used in exactly the ways the course introduced it: to mint addresses, to "
        "seal blocks, to root Merkle trees, and to mine proof-of-work puzzles. Wrapped around "
        "that primitive is Lamport's one-time signature, whose security is nothing more than "
        "the preimage resistance of the hash. The result is a small, readable, fully working "
        "multi-node network: wallets sign, blocks are mined, peers gossip, forks settle to the "
        "longest valid chain, and double-spends are caught. It runs on an ordinary laptop in "
        "seconds, with no external libraries at all."
    )

    # ══ 2 ═══════════════════════════════════════════════════
    section(2, "Why a hash-based signature is the post-quantum one", page_break=True)
    body(
        "The motivation is one paragraph long, and it is worth stating plainly. Bitcoin's "
        "secp256k1 signatures belong to the elliptic-curve family, and the discrete-logarithm "
        "problem behind that family is precisely what Shor's algorithm breaks. A quantum "
        "attacker who can run Shor at scale can watch a broadcast public key, recover the "
        "private key, and forge whatever transaction they like. The ledger does not notice "
        "anything is wrong — a forged key is still a valid key. That is the threat this "
        "project designs against."
    )
    body(
        "The hash function, by contrast, sits in a very different place. Grover's algorithm — "
        "the quantum tool that matters for hashing — does not crack SHA-256 so much as halve "
        "its effective security: 256 bits become 128, which is still far beyond reach. In other "
        "words, the primitive that anchors most of this course already carries its own "
        "post-quantum insurance, and Lamport's one-time signature is the natural way to spend "
        "it. No curves, no lattices, no exotic mathematics — only the hash we have been "
        "using all term, pointed in a new direction."
    )

    # ══ 3 ═══════════════════════════════════════════════════
    section(3, "The design, in plain terms", page_break=True)

    subsec("Wallets as one-time secrets")
    body(
        "A wallet in this network is not a private key in the elliptic-curve sense; it is a "
        "shelf of fresh secrets. On creation, the wallet draws 256 pairs of random 32-byte "
        "secrets — one for each bit of a SHA-256 digest, each bit keeping its own pair of "
        "answers (a \"zero answer\" and a \"one answer\"). The public key is simply the hash of "
        "every answer on that shelf, and the address is the hash of the public key itself: a "
        "long hex string that is different on every run, because the shelf is rebuilt from "
        "fresh randomness each time. There is no structure an attacker can exploit, because "
        "there is nothing structured — just two hundred and fifty-six pairs of coins that have "
        "never been flipped."
    )

    subsec("Signing, and why it is one-time")
    body(
        "To sign a transaction, the wallet computes the message hash and then, for each bit of "
        "that hash, slides the corresponding answer off the shelf and attaches it to the "
        "transaction. Verification is almost too simple: hash each revealed answer, and check it "
        "against the public key. It works, and it is provably as strong as the hash itself. "
        "But the honesty of the scheme lives in its limits — once an answer leaves the shelf, "
        "anyone who saw the signed message can compute what the <i>other</i> answer on that "
        "pair must have been, and from there forge signatures on any message that matches the "
        "same bits. A Lamport key is therefore, in the truest sense, one-time."
    )
    body(
        "The network enforces this limit the way the course's zero-knowledge material "
        "suggests: with a nullifier. The moment an address spends, it is recorded in a spent-set "
        "and can never spend again. Reusing a one-time key is not merely dangerous here — it is "
        "simply rejected, which the demonstration shows by trying exactly that and watching the "
        "second spend bounce off the wall."
    )

    subsec("Transactions, blocks, and the miner's reward")
    body(
        "A transaction is the smallest unit of trust in the system: who is paying whom, for how "
        "much, sealed with a revealed shelf of answers and the public key it came from. Blocks "
        "gather transactions, keep a Merkle root over them, and link to their predecessor's "
        "hash — the same chaining the course walked through with the Bitcoin paper. Mining is "
        "the course's proof-of-work in its most familiar form: the nonce is turned until the "
        "block hash begins with four leading zeros, and the miner is paid a coinbase reward of "
        "fifty units for the trouble. Because every block's hash folds in its parent's, "
        "touching one old transaction shatters every hash after it; the chain's immutability is "
        "not a policy, it is arithmetic."
    )

    subsec("Balances without a ledger")
    body(
        "One of the quietest ideas in the project is that nobody stores a balance. Balances are "
        "recounted from the chain itself, the way the Bitcoin paper recounts unspent outputs: "
        "whatever the genesis credits granted, plus everything incoming, minus everything "
        "outgoing. Any node holding the full chain can audit any address at any moment, which "
        "means the network has no central book to lose and no authority to corrupt — only the "
        "shared sequence of blocks, which every node can verify block by block."
    )

    subsec("Nodes, gossip, and the longest chain")
    body(
        "Three nodes in the demonstration hold their own copies of the chain and gossip with "
        "each other the way the course's peer-to-peer chapter describes: new transactions are "
        "whispered to every peer, mined blocks are broadcast, and when a node learns of a "
        "longer, valid chain, it adopts it wholesale — carrying over the genesis credits and "
        "the pending pool so that balances keep reconciling across the network. If two nodes "
        "ever fork, the fork that is shorter simply loses; consensus here is not a protocol "
        "meeting so much as a race the longest valid chain always wins."
    )

    # ══ 4 ═══════════════════════════════════════════════════
    section(4, "What the demonstration proves", page_break=True)
    body(
        "Rather than asserting that the network works, the project demonstrates it — and the "
        "demonstration is designed to fail loudly at every point that matters. Running "
        "<code>demo.py</code> opens a fresh three-node network, mints two wallets from "
        "fresh randomness, and then walks through the behaviours a reviewer should want to see:"
    )
    for b in [
        "Two wallet addresses print out as long hex strings — and on a second run they are "
        "different, because the secrets are genuinely fresh.",
        "Alice signs a payment of 30 to Bob, and it is accepted: <code>Alice → Bob 30 : OK</code>.",
        "Alice immediately tries to sign a second payment from the same one-time key, and the "
        "nullifier stops her: <code>BLOCKED (nullifier/double-spend)</code>.",
        "A block is mined; its hash starts with <code>0000</code>, the miner collects the "
        "fifty-unit reward, and balances recounted from the chain add up exactly.",
        "After the block is gossiped, Bob pays Carol ten across the network boundary, and "
        "Carol's node adopts the longer chain: <code>Carol chain valid: True</code>.",
        "A tamper is then injected: one old transaction is quietly altered, and the chain "
        "validation instantly flips to <code>False</code> — the arithmetic noticed. Re-mining "
        "the damaged block flips it back to <code>True</code>, showing that the chain heals "
        "by re-doing the work, not by forgiving the damage.",
        "The run closes with <code>Demo complete.</code> — every check above having passed "
        "in order.",
    ]:
        story.append(bullet(b))
    body(
        "None of these checks requires trusting the code that printed them. Each one is a "
        "recomputation: hashes recomputed from scratch, signatures re-verified, balances "
        "recounted from the blocks. That is the point of building the demonstration this way — "
        "the proof of the system lives in the system's own arithmetic."
    )

    # ══ 5 ═══════════════════════════════════════════════════
    section(5, "Project structure and how to run it", page_break=True)
    body(
        "The project is deliberately small: one core module that holds everything, one "
        "command-line demonstration that proves it, and one desktop front end that lets it be "
        "watched. Everything runs on the Python standard library alone — <code>hashlib</code>, "
        "<code>secrets</code>, <code>json</code>, <code>dataclasses</code>, and "
        "<code>tkinter</code> — so there is nothing to install."
    )
    rows = [
        ["File", "What it is, and why it exists"],
        ["pq_blockchain.py",
         "The entire network in one module: the Lamport key shelf, transactions, blocks, "
         "Merkle roots, mining, the nullifier set, and the gossiping nodes."],
        ["demo.py",
         "The command-line proof. Three nodes, two wallets, and every check a reviewer "
         "should ask for — running it and reading the output is the acceptance test."],
        ["desktop.py",
         "A Tkinter front end with three tabs: create wallets, fund and send and mine, and "
         "watch the shared chain and the nullifier set evolve live."],
        ["README.md",
         "How to run each piece, what to look for in the output, and how the repository is "
         "meant to be uploaded."],
    ]
    # Wrap cell text in Paragraphs so long descriptions break across lines
    wrapped = [[rows[0][0], rows[0][1]]]
    for f, desc in rows[1:]:
        wrapped.append([f, Paragraph(desc, st["TblC"])])
    t = table_style(Table(wrapped), [3.2 * cm, 11.5 * cm])
    t.hAlign = "LEFT"
    story.append(t)
    story.append(Spacer(1, 10))
    body("Running the demonstration takes one command, from the project folder:")
    cmd("python demo.py")
    body(
        "The desktop view is equally one command, and is the friendlier way to <i>watch</i> "
        "the network rather than to prove it:"
    )
    cmd("python desktop.py")

    # ══ 6 ═══════════════════════════════════════════════════
    section(6, "Honest limitations", page_break=True)
    body(
        "No student report is complete without the section where the scope admits itself, and "
        "the scope here is narrow on purpose — the constraint was to stay inside the lecture "
        "material, so each limitation below is a deliberate line drawn rather than an oversight:"
    )
    for b in [
        "<b>One-time addresses, enforced.</b> A wallet can spend from a given address exactly "
        "once; that is the Lamport property, not a bug. Real systems rotate keys continuously, "
        "and a key-rotation wallet was left out as beyond the course's material.",
        "<b>A shared, in-process mempool.</b> The demonstration's nodes keep one common pool "
        "of pending transactions rather than each validating and propagating independently — "
        "simpler, and sufficient to show what gossip and adoption look like.",
        "<b>A faucet instead of issuance.</b> Genesis credits are granted by the nodes for "
        "demo purposes; there is no real token issuance or economic design behind the numbers.",
        "<b>Fork resolution is the shortest possible version.</b> A node adopts a peer's "
        "chain if it is longer and valid, without searching for the common ancestor; the "
        "demonstration never meets a case where that distinction would matter.",
        "<b>No real network layer.</b> Peers are objects in one process, not sockets on the "
        "wire. The gossip is simulated, faithfully enough to prove the logic, but the "
        "plumbing of a true P2P network is out of scope.",
    ]:
        story.append(bullet(b))

    # ══ 7 ═══════════════════════════════════════════════════
    section(7, "Conclusion", page_break=True)
    body(
        "What began as a course question — <i>could a ledger survive the quantum horizon</i> — "
        "turned out to have an answer that is almost embarrassingly contained: the hash "
        "function we have used all term is already post-quantum, and Lamport's old one-time "
        "signature is the tool that turns that fact into working cryptography. Wrapped in "
        "blocks, Merkle roots, proof-of-work, and longest-chain consensus, that fact becomes "
        "a network: one that signs honestly, rejects its own double-spends, notices when it is "
        "tampered with, and agrees with its neighbours without a referee."
    )
    body(
        "If the day this report was written for ever comes, a ledger built on nothing more "
        "stubborn than SHA-256 should still be standing — recounting its balances from its "
        "blocks, exactly as it has done in the demonstration on every ordinary laptop it has "
        "run on so far. That durability, earned with no exotic mathematics and no external "
        "dependencies, is the project's claim, and the demonstration in Section 4 is the "
        "receipt."
    )

    # ══ A ═══════════════════════════════════════════════════
    section("A", "Appendix — screenshots of the running project", page_break=True)
    body(
        "For the reader who would rather see the project working than read about it, this "
        "appendix collects three captures: the full command-line demonstration as it "
        "prints, and the two most informative views of the desktop application."
    )
    body(
        "Figure A1 is the output of <code>python demo.py</code>. Read it top to bottom and "
        "you have watched the entire claim of Section 4 pass: a fresh wallet, a payment that "
        "lands, a double-spend that is refused, a block whose hash begins with "
        "<code>0000</code>, a tamper that the arithmetic notices, and a network that settles "
        "on the longest valid chain."
    )
    base = os.path.dirname(os.path.abspath(__file__))
    terminal = os.path.join(base, "assets", "terminal_demo.png")
    gui_tx = os.path.join(base, "assets", "gui_transactions.png")
    gui_bc = os.path.join(base, "assets", "gui_blockchain.png")
    if os.path.exists(terminal):
        story.append(Image(terminal, width=14.5 * cm, height=19.5 * cm))
        story.append(P("Cap", "Figure A1 — Output of the command-line demonstration (demo.py)"))
    if os.path.exists(gui_tx):
        story.append(Image(gui_tx, width=15.4 * cm, height=10.5 * cm))
        story.append(P("Cap", "Figure A2 — Desktop application, Transactions tab: two wallets created, a "
                             "faucet credit, a signed payment, and a mined block"))
    if os.path.exists(gui_bc):
        story.append(Image(gui_bc, width=15.4 * cm, height=10.5 * cm))
        story.append(P("Cap", "Figure A3 — Desktop application, Blockchain tab: the shared chain with its "
                             "validity flag and the nullifier (spent-address) set"))

    doc.build(story)
    print(f"Report created: {output_path}  ({os.path.getsize(output_path):,} bytes)")


if __name__ == "__main__":
    build_report_pdf("Report.pdf")
