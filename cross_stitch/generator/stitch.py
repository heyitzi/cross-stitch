from io import BytesIO
from math import sqrt
from pathlib import Path
from PIL import Image
import numpy as np
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet


DMC = {
    "310": ("Black", (0, 0, 0)),
    "317": ("Pewter Gray", (108, 108, 108)),
    "318": ("Steel Gray", (171, 171, 171)),
    "414": ("Steel Gray Dark", (140, 140, 140)),
    "415": ("Pearl Gray", (211, 211, 214)),
    "762": ("Pearl Gray Very Light", (236, 236, 236)),
    "168": ("Pewter Very Light", (209, 209, 209)),
    "169": ("Pewter Light", (132, 132, 132)),
    "170": ("Pewter", (115, 115, 115)),
    "645": ("Beaver Gray Very Dark", (74, 64, 57)),
    "646": ("Beaver Gray Dark", (92, 84, 77)),
    "648": ("Beaver Gray Light", (188, 180, 172)),
    "3865": ("Winter White", (249, 247, 241)),
    "White": ("White", (255, 255, 255)),
    "797": ("Royal Blue", (19, 71, 125)),
    "798": ("Delft Blue Dark", (70, 106, 142)),
    "799": ("Blue", (66, 110, 150)),
    "820": ("Royal Blue Dark", (14, 54, 92)),
    "823": ("Navy Blue Dark", (33, 48, 99)),
    "775": ("Baby Blue Very Light", (217, 235, 241)),
    "3841": ("Baby Blue Pale", (205, 223, 237)),
    "550": ("Violet Very Dark", (92, 24, 78)),
    "552": ("Violet Medium", (128, 58, 107)),
    "553": ("Violet", (163, 99, 139)),
    "554": ("Violet Very Light", (243, 225, 241)),
    "3810": ("Turquoise Dark", (72, 142, 154)),
    "3811": ("Turquoise Very Light", (188, 227, 230)),
    "3842": ("Teal Green Dark", (50, 102, 124)),
    "3843": ("Electric Blue", (20, 170, 208)),
    "995": ("Electric Blue Dark", (38, 150, 182)),
    "964": ("Seagreen Light", (169, 226, 216)),
    "699": ("Green", (0, 92, 9)),
    "701": ("Green Light", (79, 179, 75)),
    "702": ("Kelly Green", (71, 167, 47)),
    "703": ("Chartreuse", (123, 181, 71)),
    "704": ("Chartreuse Bright", (158, 207, 52)),
    "469": ("Avocado Green", (114, 132, 60)),
    "470": ("Avocado Light", (148, 171, 79)),
    "472": ("Avocado Ultra Light", (216, 228, 152)),
    "666": ("Bright Red", (227, 29, 66)),
    "321": ("Red", (208, 0, 33)),
    "349": ("Coral Dark", (210, 16, 53)),
    "3712": ("Salmon Medium", (241, 135, 135)),
    "3713": ("Salmon Very Light", (255, 226, 226)),
    "3716": ("Dusty Rose Medium", (255, 153, 153)),
    "963": ("Dusty Rose Ultra Very Light", (255, 215, 215)),
    "223": ("Shell Pink Light", (255, 192, 176)),
    "224": ("Shell Pink Very Light", (255, 214, 204)),
    "225": ("Shell Pink Ultra Very Light", (255, 223, 213)),
    "3823": ("Yellow Ultra Pale", (255, 253, 227)),
    "743": ("Yellow Medium", (255, 211, 0)),
    "444": ("Lemon Dark", (255, 204, 0)),
    "742": ("Tangerine Light", (255, 191, 87)),
    "741": ("Tangerine Medium", (255, 163, 43)),
    "740": ("Tangerine", (255, 139, 0)),
}

SYMBOLS = list("!@#$%^&*()-_=+[]{}<>?/|~.,:;ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")


def nearest_dmc(rgb):
    rgb = tuple(int(c) for c in rgb)
    best_code = None
    best_dist = 1e9
    for code, (_, dmc_rgb) in DMC.items():
        d = sqrt(sum((rgb[i] - dmc_rgb[i]) ** 2 for i in range(3)))
        if d < best_dist:
            best_dist = d
            best_code = code
    return best_code


def symbol_for_index(index):
    if index < len(SYMBOLS):
        return SYMBOLS[index]

    base = len(SYMBOLS)
    first = SYMBOLS[index // base - 1]
    second = SYMBOLS[index % base]
    return f"{first}{second}"


def symbol_text_color(rgb):
    r, g, b = (c / 255 for c in rgb)

    def to_linear(channel):
        if channel <= 0.03928:
            return channel / 12.92
        return ((channel + 0.055) / 1.055) ** 2.4

    r_lin = to_linear(r)
    g_lin = to_linear(g)
    b_lin = to_linear(b)
    luminance = 0.2126 * r_lin + 0.7152 * g_lin + 0.0722 * b_lin

    contrast_white = 1.05 / (luminance + 0.05)
    contrast_black = (luminance + 0.05) / 0.05
    return colors.white if contrast_white >= contrast_black else colors.black


def table_cell_size(grid_size, usable_width, usable_height):
    base = int(min(usable_width, usable_height) / grid_size)
    return max(4, min(14, base))


def add_preview_table(story, quant_pixels, grid_size, cell):
    preview = [["" for _ in range(grid_size)] for _ in range(grid_size)]
    table = Table(preview, colWidths=cell, rowHeights=cell)
    style_cmds = [("BOX", (0, 0), (-1, -1), 0.8, colors.black)]

    for y in range(grid_size):
        for x in range(grid_size):
            rgb = tuple(quant_pixels[y, x])
            style_cmds.append(
                ("BACKGROUND", (x, y), (x, y), colors.Color(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255))
            )
            style_cmds.append(("GRID", (x, y), (x, y), 0.15, colors.black))
            if (x + 1) % 10 == 0:
                style_cmds.append(("LINEAFTER", (x, 0), (x, -1), 0.8, colors.black))
            if (y + 1) % 10 == 0:
                style_cmds.append(("LINEBELOW", (0, y), (-1, y), 0.8, colors.black))

    table.setStyle(TableStyle(style_cmds))
    story.append(table)


def add_symbol_table(story, pattern, quant_pixels, grid_size, cell):
    table = Table(pattern, colWidths=cell, rowHeights=cell)
    style_cmds = [
        ("BOX", (0, 0), (-1, -1), 0.8, colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, -1), "Courier-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), max(4, int(cell * 0.58))),
        ("LEADING", (0, 0), (-1, -1), max(4, int(cell * 0.58))),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]

    for y in range(grid_size):
        for x in range(grid_size):
            rgb = tuple(quant_pixels[y, x])
            style_cmds.append(
                ("BACKGROUND", (x, y), (x, y), colors.Color(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255))
            )
            style_cmds.append(("TEXTCOLOR", (x, y), (x, y), symbol_text_color(rgb)))
            style_cmds.append(("GRID", (x, y), (x, y), 0.15, colors.black))
            if (x + 1) % 10 == 0:
                style_cmds.append(("LINEAFTER", (x, 0), (x, -1), 0.8, colors.black))
            if (y + 1) % 10 == 0:
                style_cmds.append(("LINEBELOW", (0, y), (-1, y), 0.8, colors.black))

    table.setStyle(TableStyle(style_cmds))
    story.append(table)


def add_flat_preview_image(story, quantized_img, doc):
    max_preview_size = 1200
    scale = max(1, max_preview_size // max(quantized_img.size))
    pixelated = quantized_img.resize(
        (quantized_img.width * scale, quantized_img.height * scale),
        Image.NEAREST,
    )
    image_buffer = BytesIO()
    pixelated.save(image_buffer, format="PNG")
    image_buffer.seek(0)

    preview = RLImage(image_buffer)
    max_width = doc.width
    max_height = doc.height - 120
    preview.drawWidth = min(max_width, max_height)
    preview.drawHeight = preview.drawWidth
    story.append(preview)


def generate_pattern(input_path, output_path, grid_size, max_colors):
    input_path = Path(input_path)
    output_path = Path(output_path)

    img = Image.open(input_path).convert("RGB")
    img = img.resize((grid_size, grid_size), Image.NEAREST)
    quantized_img = img.quantize(colors=max_colors).convert("RGB")
    quant_pixels = np.array(quantized_img)
    dmc_counts = {}
    dmc_grid = []

    for y in range(grid_size):
        row = []
        for x in range(grid_size):
            q = tuple(quant_pixels[y, x])
            code = nearest_dmc(q)
            row.append(code)
            dmc_counts[code] = dmc_counts.get(code, 0) + 1
        dmc_grid.append(row)

    palette = [c for c, _ in sorted(dmc_counts.items(), key=lambda x: -x[1])]
    colors_used = len(palette)

    color_to_symbol = {}
    for i, code in enumerate(palette):
        color_to_symbol[code] = symbol_for_index(i)

    pattern = []
    for y in range(grid_size):
        row = []
        for x in range(grid_size):
            row.append(color_to_symbol[dmc_grid[y][x]])
        pattern.append(row)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=24,
        rightMargin=24,
        topMargin=24,
        bottomMargin=24,
    )
    styles = getSampleStyleSheet()
    story = []

    cell = table_cell_size(grid_size, doc.width, doc.height - 130)

    story.append(Paragraph("Full Colour Preview", styles["Title"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Pixelated full image without grid lines.", styles["Normal"]))
    story.append(Spacer(1, 14))
    add_flat_preview_image(story, quantized_img, doc)

    story.append(PageBreak())
    story.append(Paragraph("Cross Stitch Pattern Preview", styles["Title"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"{grid_size} × {grid_size} stitches", styles["Normal"]))
    story.append(Paragraph("All stitches are full cross stitches.", styles["Normal"]))
    story.append(Spacer(1, 10))
    add_preview_table(story, quant_pixels, grid_size, cell)

    story.append(PageBreak())
    story.append(Paragraph("Cross Stitch Symbol Pattern", styles["Title"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Use this chart to stitch. Every cell is one full cross.", styles["Normal"]))
    story.append(Spacer(1, 10))
    add_symbol_table(story, pattern, quant_pixels, grid_size, cell)
    story.append(Spacer(1, 20))

    story.append(PageBreak())
    story.append(Paragraph("Floss Legend", styles["Title"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Symbol to DMC color mapping.", styles["Normal"]))
    story.append(Spacer(1, 10))

    legend = [["Symbol", "Swatch", "DMC Code", "Color Name", "Stitches"]]
    legend_rows = []
    for code, sym in color_to_symbol.items():
        name = DMC[code][0]
        stitch_count = dmc_counts[code]
        legend_rows.append((stitch_count, code, [sym, "", code, name, str(stitch_count)]))

    for _, _, row in sorted(legend_rows, key=lambda item: -item[0]):
        legend.append(row)

    legend_table = Table(legend, colWidths=[60, 60, 80, 260, 70])
    style_cmds = [
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (3, 1), (3, -1), "LEFT"),
        ("FONTNAME", (0, 1), (0, -1), "Courier-Bold"),
    ]

    for row_index, (_, code, _) in enumerate(sorted(legend_rows, key=lambda item: -item[0]), start=1):
        color = DMC[code][1]
        rgb = colors.Color(color[0] / 255, color[1] / 255, color[2] / 255)
        style_cmds.append(("BACKGROUND", (1, row_index), (1, row_index), rgb))

    legend_table.setStyle(TableStyle(style_cmds))
    story.append(legend_table)

    doc.build(story)
    return colors_used
