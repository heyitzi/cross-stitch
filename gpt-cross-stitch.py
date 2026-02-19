"""
IMAGE → CROSS STITCH PATTERN (DMC + SYMBOLS)

Requirements:
pip install pillow numpy reportlab

Usage:
Set INPUT_IMAGE path.
Run script.
PDF pattern is generated.
"""

from PIL import Image
import numpy as np
from math import sqrt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet


# ---------------- USER SETTINGS ----------------
INPUT_IMAGE = "input.png"          # path to source image
OUTPUT_PDF = "cross_stitch.pdf"    # output pattern file
GRID_SIZE = 50                     # stitches per side
COLOR_STEP = 32                    # colour reduction strength


# ---------------- DMC RGB APPROX TABLE ----------------
DMC = {
    "310": ("Black", (0,0,0)),
    "317": ("Pewter Gray", (108,108,108)),
    "318": ("Steel Gray", (171,171,171)),
    "414": ("Steel Gray Dark", (140,140,140)),
    "415": ("Pearl Gray", (211,211,214)),
    "762": ("Pearl Gray Very Light", (236,236,236)),
    "168": ("Pewter Very Light", (209,209,209)),
    "169": ("Pewter Light", (132,132,132)),
    "170": ("Pewter", (115,115,115)),
    "645": ("Beaver Gray Very Dark", (74,64,57)),
    "646": ("Beaver Gray Dark", (92,84,77)),
    "648": ("Beaver Gray Light", (188,180,172)),
    "3865": ("Winter White", (249,247,241)),
    "White": ("White", (255,255,255)),

    "797": ("Royal Blue", (19,71,125)),
    "798": ("Delft Blue Dark", (70,106,142)),
    "799": ("Blue", (66,110,150)),
    "820": ("Royal Blue Dark", (14,54,92)),
    "823": ("Navy Blue Dark", (33,48,99)),
    "775": ("Baby Blue Very Light", (217,235,241)),
    "3841": ("Baby Blue Pale", (205,223,237)),

    "550": ("Violet Very Dark", (92,24,78)),
    "552": ("Violet Medium", (128,58,107)),
    "553": ("Violet", (163,99,139)),
    "554": ("Violet Very Light", (243,225,241)),

    "3810": ("Turquoise Dark", (72,142,154)),
    "3811": ("Turquoise Very Light", (188,227,230)),
    "3842": ("Teal Green Dark", (50,102,124)),
    "3843": ("Electric Blue", (20,170,208)),
    "995": ("Electric Blue Dark", (38,150,182)),
    "964": ("Seagreen Light", (169,226,216)),

    "699": ("Green", (0,92,9)),
    "701": ("Green Light", (79,179,75)),
    "702": ("Kelly Green", (71,167,47)),
    "703": ("Chartreuse", (123,181,71)),
    "704": ("Chartreuse Bright", (158,207,52)),
    "469": ("Avocado Green", (114,132,60)),
    "470": ("Avocado Light", (148,171,79)),
    "472": ("Avocado Ultra Light", (216,228,152)),

    "666": ("Bright Red", (227,29,66)),
    "321": ("Red", (208,0,33)),
    "349": ("Coral Dark", (210,16,53)),
    "3712": ("Salmon Medium", (241,135,135)),
    "3713": ("Salmon Very Light", (255,226,226)),
    "3716": ("Dusty Rose Medium", (255,153,153)),
    "963": ("Dusty Rose Ultra Very Light", (255,215,215)),
    "223": ("Shell Pink Light", (255,192,176)),
    "224": ("Shell Pink Very Light", (255,214,204)),
    "225": ("Shell Pink Ultra Very Light", (255,223,213)),

    "3823": ("Yellow Ultra Pale", (255,253,227)),
    "743": ("Yellow Medium", (255,211,0)),
    "444": ("Lemon Dark", (255,204,0)),
    "742": ("Tangerine Light", (255,191,87)),
    "741": ("Tangerine Medium", (255,163,43)),
    "740": ("Tangerine", (255,139,0)),
}


# ---------------- HELPERS ----------------
def quantize(rgb, step):
    return tuple((np.array(rgb)//step)*step)

def nearest_dmc(rgb):
    best_code = None
    best_dist = 1e9
    for code, (_, dmc_rgb) in DMC.items():
        d = sqrt(sum((rgb[i]-dmc_rgb[i])**2 for i in range(3)))
        if d < best_dist:
            best_dist = d
            best_code = code
    return best_code


# ---------------- IMAGE PROCESS ----------------
img = Image.open(INPUT_IMAGE).convert("RGB")
img = img.resize((GRID_SIZE, GRID_SIZE), Image.NEAREST)
pixels = np.array(img)

quant_pixels = np.zeros_like(pixels)
counts = {}

for y in range(GRID_SIZE):
    for x in range(GRID_SIZE):
        q = quantize(pixels[y, x], COLOR_STEP)
        quant_pixels[y, x] = q
        counts[q] = counts.get(q, 0) + 1

palette = [c for c, _ in sorted(counts.items(), key=lambda x: -x[1])]
palette_to_dmc = {c: nearest_dmc(c) for c in palette}


# ---------------- SYMBOL SET (NO LETTERS / NUMBERS) ----------------
SYMBOLS = list("!@#$%^&*()-_=+[]{}<>?/|~.,:;")

color_to_symbol = {}
for i, c in enumerate(palette):
    color_to_symbol[c] = SYMBOLS[i % len(SYMBOLS)]


# ---------------- BUILD GRID ----------------
pattern = []
for y in range(GRID_SIZE):
    row = []
    for x in range(GRID_SIZE):
        row.append(color_to_symbol[tuple(quant_pixels[y, x])])
    pattern.append(row)


# ---------------- PDF ----------------
doc = SimpleDocTemplate(OUTPUT_PDF)
styles = getSampleStyleSheet()
story = []

story.append(Paragraph("Cross Stitch Pattern", styles["Title"]))
story.append(Spacer(1, 10))
story.append(Paragraph(f"{GRID_SIZE} × {GRID_SIZE} stitches", styles["Normal"]))
story.append(Spacer(1, 10))

cell = 10
table = Table(pattern, colWidths=cell, rowHeights=cell)

style_cmds = []
for y in range(GRID_SIZE):
    for x in range(GRID_SIZE):
        rgb = tuple(quant_pixels[y, x])
        style_cmds.append(("BACKGROUND",(x,y),(x,y),colors.Color(rgb[0]/255, rgb[1]/255, rgb[2]/255)))
        style_cmds.append(("BOX",(x,y),(x,y),0.1,colors.black))

table.setStyle(TableStyle(style_cmds))
story.append(table)
story.append(Spacer(1, 20))

story.append(Paragraph("DMC Floss Legend", styles["Heading2"]))

legend = [["Symbol","DMC","Name"]]
for color, sym in color_to_symbol.items():
    code = palette_to_dmc[color]
    name = DMC[code][0]
    legend.append([sym, code, name])

legend_table = Table(legend)
legend_table.setStyle(TableStyle([("GRID",(0,0),(-1,-1),0.5,colors.black)]))
story.append(legend_table)

doc.build(story)

