"""Saturday world briefing rendered as one square image.
This module paints the 5 December 2026 edition onto a
1024 by 1024 canvas with a dark green masthead, a market
lead story and four supporting briefs in a numbered list.
It encodes with Pillow if importable, otherwise it falls
back to a hand rolled PNG writer in the standard library.
Repeated runs produce byte identical files.
"""
import binascii
import os
import struct
import zlib

SIZE = 1024

GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "01010", "00100", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
}

PINE = (14, 46, 38)
WINE = (122, 32, 48)
BRASS = (202, 166, 42)
CREAM = (248, 245, 236)
CHAR = (30, 30, 32)
GREY = (96, 99, 106)
PALE = (208, 220, 210)
SNOW = (255, 255, 255)


class Sheet:
    def __init__(self):
        self.pix = bytearray(SIZE * SIZE * 3)

    def paint_bg(self, col):
        self.pix[:] = bytes(col) * (SIZE * SIZE)

    def box(self, left, top, right, bottom, col):
        left = max(0, left); top = max(0, top)
        right = min(SIZE, right); bottom = min(SIZE, bottom)
        rr, gg, bb = col
        for yy in range(top, bottom):
            off = yy * SIZE * 3
            for xx in range(left, right):
                j = off + xx * 3
                self.pix[j] = rr; self.pix[j + 1] = gg; self.pix[j + 2] = bb

    def disc(self, cx, cy, rad, col):
        rr, gg, bb = col
        for yy in range(cy - rad, cy + rad + 1):
            if yy < 0 or yy >= SIZE:
                continue
            for xx in range(cx - rad, cx + rad + 1):
                if xx < 0 or xx >= SIZE:
                    continue
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= rad * rad:
                    j = (yy * SIZE + xx) * 3
                    self.pix[j] = rr; self.pix[j + 1] = gg; self.pix[j + 2] = bb

    def draw(self, x, y, txt, k, col, gap=1):
        pen = x
        for ch in txt.upper():
            pat = GLYPHS.get(ch, GLYPHS[" "])
            for r in range(7):
                for cc in range(5):
                    if pat[r][cc] == "1":
                        self.box(pen + cc * k, y + r * k, pen + (cc + 1) * k, y + (r + 1) * k, col)
            pen += (5 + gap) * k
        return pen

    def width(self, txt, k, gap=1):
        return 0 if not txt else len(txt) * (5 + gap) * k - gap * k

    def fold(self, txt, k, limit, gap=1):
        out = []
        cur = ""
        for wd in txt.split(" "):
            cand = wd if not cur else cur + " " + wd
            if self.width(cand, k, gap) <= limit:
                cur = cand
            else:
                if cur:
                    out.append(cur)
                cur = wd
        if cur:
            out.append(cur)
        return out

    def para(self, x, y, txt, k, col, limit, step=6, gap=1):
        cy = y
        for ln in self.fold(txt, k, limit, gap):
            self.draw(x, cy, ln, k, col, gap)
            cy += 7 * k + step
        return cy


def compose():
    # Lay out masthead first, then the lead, the briefs and the footer.
    s = Sheet()
    s.paint_bg(CREAM)
    s.box(0, 0, SIZE, 196, PINE)
    s.box(0, 196, SIZE, 202, BRASS)
    s.draw(48, 30, "THE WORLD IN ONE IMAGE", 2, BRASS)
    s.draw(48, 62, "SATURDAY 5 DECEMBER 2026", 4, SNOW)
    s.draw(48, 132, "FIVE STORIES FROM AROUND THE GLOBE", 2, PALE)
    s.box(884, 28, 976, 120, BRASS)
    s.draw(914, 48, "5", 8, PINE)
    s.box(48, 236, 56, 470, WINE)
    s.draw(76, 236, "MARKETS", 2, WINE)
    yy = s.para(76, 264, "Bitcoin slides through $46,000", 4, CHAR, 880, 8)
    s.para(76, yy + 4, "BTC tumbled about 14% in a day to near $44,400 as trapped longs rushed for the exits.", 2, GREY, 880, 6)
    s.box(48, 486, 976, 488, (208, 203, 190))
    items = [
        ("1", "TECH", "Nvidia delays quarterly report", "The chip giant pushed back its earnings release, rattling an already nervous AI trade."),
        ("2", "EUROPE", "Paris and London blast forged call", "France and the UK denounced a fake Macron-Burnham call record aired by Moscow."),
        ("3", "USA", "Trump: Putin unlikely at Miami G20", "Trump said Putin is unlikely to show at the Miami G20, dimming hopes of a summit thaw."),
        ("4", "ISRAEL", "Eisenkot tasked to form government", "Israel's president asked Eisenkot to try forming a government as coalition talks stalled."),
    ]
    top = 516
    for num, tag, head, body in items:
        s.disc(76, top + 20, 22, PINE)
        wnum = s.width(num, 3)
        s.draw(76 - wnum // 2, top + 10, num, 3, SNOW)
        s.draw(118, top, tag, 2, WINE)
        nxt = s.para(118, top + 22, head, 3, CHAR, 840, 6)
        s.para(118, nxt + 2, body, 2, GREY, 840, 5)
        top += 108
        if num != "4":
            s.box(118, top - 14, 976, top - 13, (222, 217, 203))
    note = "Reported on Saturday 5 December 2026. Sources: Reuters, AP and BBC."
    fy = 956
    for ln in s.fold(note, 2, 880):
        fw = s.width(ln, 2)
        s.draw((SIZE - fw) // 2, fy, ln, 2, GREY)
        fy += 26
    return s


def encode_stdlib(sheet):
    stride = SIZE * 3
    blob = bytearray()
    for yy in range(SIZE):
        blob.append(0)
        blob.extend(sheet.pix[yy * stride:(yy + 1) * stride])
    packed = zlib.compress(bytes(blob), 9)

    def seg(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    head = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + seg(b"IHDR", head) + seg(b"IDAT", packed) + seg(b"IEND", b"")


def run():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.png")
    sheet = compose()
    forced = os.environ.get("MAKEFUN_FORCE_STDLIB", "") == "1"
    saved = False
    if not forced:
        try:
            from PIL import Image
            Image.frombytes("RGB", (SIZE, SIZE), bytes(sheet.pix)).save(target, format="PNG", optimize=False)
            saved = True
        except Exception:
            saved = False
    if not saved:
        with open(target, "wb") as fh:
            fh.write(encode_stdlib(sheet))
    print(target)


if __name__ == "__main__":
    run()
