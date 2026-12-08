# create a merge of proggy and fusion pixel font, mainly for Ghostty since it
# doesn't support size config for fallback font

# https://github.com/ghostty-org/ghostty/discussions/2973

import subprocess
import sys

brewpath = subprocess.check_output(
    ["brew", "--prefix", "fonttools"],
    text=True
).strip()

sys.path.insert(0, f"{brewpath}/libexec/lib/python3.15/site-packages")

import fontforge
import psMat
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._n_a_m_e import NameRecord

MAIN_FONT = "ProggySquare.ttf"
CJK_FONT = "fusion-pixel-10px-monospaced-zh_hans.ttf"
OUTPUT = "Pixel.ttf"

FAMILY = "Pixel"
STYLE = "Regular"
VERSION = "1.000"
SCALE = 1.3

# 1. Open fonts
main = fontforge.open(MAIN_FONT)
cjk = fontforge.open(CJK_FONT)

# 2. Scale CJK glyphs
for glyph in cjk.glyphs():
    if glyph.isWorthOutputting():
        glyph.transform(psMat.scale(SCALE))
        glyph.width = round(glyph.width * SCALE)

# 3. Merge CJK into main font
main.mergeFonts(cjk)

# 4. Set FontForge metadata
main.fontname = f"{FAMILY}-{STYLE}"
main.familyname = FAMILY
main.fullname = f"{FAMILY} {STYLE}"
main.weight = STYLE
main.os2_version = 4

# 5. Generate TTF
main.generate(OUTPUT)
main.close()

# 6. Normalize OpenType name table
font = TTFont(OUTPUT)
table = font["name"]

names = {
    0: "Copyright 2026",
    1: FAMILY,
    2: STYLE,
    3: f"{FAMILY} {STYLE} {VERSION}",
    4: f"{FAMILY} {STYLE}",
    5: f"Version {VERSION}",
    6: f"{FAMILY}-{STYLE}",
    16: FAMILY,
    17: STYLE,
}

# Preserve unrelated name records
table.names = [
    record for record in table.names
    if record.nameID not in names
]

# Add Windows and Macintosh records
for name_id, value in names.items():
    for platform_id, encoding_id, language_id in [
        (3, 1, 0x409),
        (1, 0, 0),
    ]:
        record = NameRecord()
        record.nameID = name_id
        record.platformID = platform_id
        record.platEncID = encoding_id
        record.langID = language_id
        record.string = value.encode(
            "utf-16-be" if platform_id == 3 else "mac_roman"
        )
        table.names.append(record)

# 7. Save
font.save(OUTPUT)

# 8. Reopen and validate basic structure
check = TTFont(OUTPUT)
check.ensureDecompiled()

assert check["OS/2"].version >= 0
assert check["head"].unitsPerEm > 0
assert check["name"].getDebugName(1) == FAMILY
assert check["name"].getDebugName(6) == f"{FAMILY}-{STYLE}"

print("Successfully generated:", OUTPUT)
print("Glyphs:", len(check.getBestCmap()))
print("Family:", check["name"].getDebugName(1))
print("PostScript:", check["name"].getDebugName(6))
