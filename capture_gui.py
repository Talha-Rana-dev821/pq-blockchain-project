#!/usr/bin/env python
"""Drive the Tkinter desktop app through a realistic session and capture
screenshots of the Transactions and Blockchain tabs.

The grab is done with BitBlt against the window's own GDI device context
(via winfo_id), which is immune to DPI scaling and to the grab region
missing the window. Output:
  assets/gui_transactions.png, assets/gui_blockchain.png
(embedded by generate_report_pdf.py).
"""
import ctypes
import os
from ctypes import wintypes
from PIL import Image, ImageDraw, ImageFont

import desktop

BASE = os.path.dirname(os.path.abspath(__file__))
TITLE = "Post-Quantum Secure Blockchain Transaction Network"
WINDIR = os.environ.get("WINDIR", r"C:\Windows")

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
SRCCOPY = 0x00CC0020


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", ctypes.c_uint32),
        ("biWidth", ctypes.c_int32),
        ("biHeight", ctypes.c_int32),
        ("biPlanes", ctypes.c_uint16),
        ("biBitCount", ctypes.c_uint16),
        ("biCompression", ctypes.c_uint32),
        ("biSizeImage", ctypes.c_uint32),
        ("biXPelsPerMeter", ctypes.c_int32),
        ("biYPelsPerMeter", ctypes.c_int32),
        ("biClrUsed", ctypes.c_uint32),
        ("biClrImportant", ctypes.c_uint32),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER),
                ("bmiColors", ctypes.c_ulong * 3)]


def grab_window_dc(app):
    """Grab the Tk window's client area directly from its window DC."""
    hwnd = app.winfo_id()
    rect = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    if w <= 0 or h <= 0:
        raise RuntimeError(f"bad client rect {w}x{h}")

    hdc = user32.GetDC(hwnd)
    mem = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    old = gdi32.SelectObject(mem, bmp)
    ok = gdi32.BitBlt(mem, 0, 0, w, h, hdc, 0, 0, SRCCOPY)
    user32.ReleaseDC(hwnd, hdc)
    if not ok:
        raise RuntimeError("BitBlt failed")

    info = BITMAPINFO()
    info.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    info.bmiHeader.biWidth = w
    info.bmiHeader.biHeight = -h  # bottom-up
    info.bmiHeader.biBitCount = 32
    info.bmiHeader.biCompression = 0
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(info), 0)

    gdi32.SelectObject(mem, old)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem)

    img = Image.frombuffer("RGBX", (w, h), buf.raw, "raw", "BGRA", 0, 1)
    return img.convert("RGB")


def with_titlebar(client):
    bar_h = 34
    navy = (11, 29, 58)
    w = client.width
    full = Image.new("RGB", (w, client.height + bar_h), navy)
    d = ImageDraw.Draw(full)
    font = ImageFont.truetype(os.path.join(WINDIR, "Fonts", "segoeui.ttf"), 14)
    d.text((14, 8), TITLE, font=font, fill=(255, 255, 255))
    for i, col in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        cx = w - 20 - i * 22
        d.ellipse([cx - 7, bar_h // 2 - 7, cx + 7, bar_h // 2 + 7], fill=col)
    full.paste(client, (0, bar_h))
    return full


def main():
    app = desktop.App()
    app.geometry("960x640+80+80")
    app.lift()
    app.attributes("-topmost", True)
    app.update_idletasks()
    app.update()

    def start():
        app.name_var.set("alice")
        app.create_wallet()
        app.name_var.set("bob")
        app.create_wallet()
        app.update()
        app.after(300, tx_tab)

    def tx_tab():
        app.notebook.select(1)
        app.update()
        app.sender_var.set("alice")
        app.to_var.set("bob")
        app.amount_var.set("30")
        app.faucet()
        app.update()
        app.send()
        app.update()
        app.mine()  # proof-of-work: blocks a few seconds, fine inside the loop
        app.update()
        app.after(400, grab_tx)

    def grab_tx():
        with_titlebar(grab_window_dc(app)) \
            .save(os.path.join(BASE, "assets", "gui_transactions.png"))
        print("Saved assets/gui_transactions.png")
        app.notebook.select(2)
        app.update()
        app.after(400, grab_chain)

    def grab_chain():
        with_titlebar(grab_window_dc(app)) \
            .save(os.path.join(BASE, "assets", "gui_blockchain.png"))
        print("Saved assets/gui_blockchain.png")
        app.destroy()

    app.after(500, start)
    app.mainloop()


if __name__ == "__main__":
    main()
