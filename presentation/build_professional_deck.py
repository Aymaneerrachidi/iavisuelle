from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "final"
OUTPUT = ROOT / "presentation" / "Prism_soutenance_10min.pptx"

INK = "0B1324"
INK_2 = "16243D"
BLUE = "315EFB"
CYAN = "36C8D8"
CORAL = "F26B5E"
PAPER = "F3F6F8"
WHITE = "FFFFFF"
MUTED = "617086"
LINE = "D9E0E8"
GREEN = "30B783"


def rgb(value: str) -> RGBColor:
    value = value.lstrip("#")
    return RGBColor(int(value[:2], 16), int(value[2:4], 16), int(value[4:], 16))


def add_text(
    slide: Any,
    text: str,
    x: float,
    y: float,
    width: float,
    height: float,
    *,
    size: float = 20,
    color: str = INK,
    bold: bool = False,
    font: str = "Aptos",
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
) -> Any:
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(width), Inches(height))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.alignment = align
    paragraph.font.name = font
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = rgb(color)
    return shape


def add_panel(
    slide: Any,
    x: float,
    y: float,
    width: float,
    height: float,
    *,
    fill: str = WHITE,
    line: str = LINE,
    radius: MSO_SHAPE = MSO_SHAPE.ROUNDED_RECTANGLE,
) -> Any:
    shape = slide.shapes.add_shape(radius, Inches(x), Inches(y), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(line)
    shape.line.width = Pt(0.8)
    return shape


def set_background(slide: Any, color: str) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def add_footer(slide: Any, number: int, *, dark: bool = False) -> None:
    color = "A9B6CA" if dark else MUTED
    add_text(
        slide,
        "PRISM · VLM LAB",
        0.7,
        7.12,
        3.0,
        0.16,
        size=7.5,
        color=color,
        bold=True,
        font="Aptos Mono",
    )
    add_text(
        slide,
        f"{number:02d} / 08",
        11.75,
        7.10,
        0.85,
        0.18,
        size=7.5,
        color=color,
        bold=True,
        align=PP_ALIGN.RIGHT,
        font="Aptos Mono",
    )


def base_slide(
    presentation: Presentation,
    number: int,
    section: str,
    title: str,
    *,
    dark: bool = False,
) -> Any:
    slide = presentation.slides.add_slide(presentation.slide_layouts[6])
    set_background(slide, INK if dark else PAPER)
    title_color = WHITE if dark else INK
    add_text(
        slide,
        section.upper(),
        0.72,
        0.42,
        4.0,
        0.24,
        size=9,
        color=CYAN if dark else BLUE,
        bold=True,
        font="Aptos Mono",
    )
    add_text(
        slide,
        title,
        0.72,
        0.82,
        11.8,
        0.72,
        size=28,
        color=title_color,
        bold=True,
        font="Aptos Display",
    )
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.72), Inches(1.62), Inches(0.72), Inches(0.045)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = rgb(CYAN if dark else BLUE)
    accent.line.fill.background()
    add_footer(slide, number, dark=dark)
    return slide


def stat_card(
    slide: Any,
    value: str,
    label: str,
    x: float,
    y: float,
    *,
    accent: str,
    width: float = 2.7,
    dark: bool = False,
) -> None:
    fill = INK_2 if dark else WHITE
    line = INK_2 if dark else LINE
    add_panel(slide, x, y, width, 1.18, fill=fill, line=line)
    add_text(
        slide,
        value,
        x + 0.18,
        y + 0.14,
        width - 0.36,
        0.44,
        size=24,
        color=accent,
        bold=True,
        font="Aptos Display",
    )
    add_text(
        slide,
        label,
        x + 0.18,
        y + 0.68,
        width - 0.36,
        0.28,
        size=10,
        color="D5DEEA" if dark else MUTED,
        bold=True,
    )


def bullet_list(
    slide: Any,
    bullets: list[str],
    x: float,
    y: float,
    width: float,
    height: float,
    *,
    size: float = 16,
    color: str = INK,
) -> None:
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(width), Inches(height))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    for index, item in enumerate(bullets):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = item
        paragraph.font.name = "Aptos"
        paragraph.font.size = Pt(size)
        paragraph.font.color.rgb = rgb(color)
        paragraph.space_after = Pt(11)
        paragraph.text = f"•  {paragraph.text}"


def build() -> Path:
    metrics = json.loads((RESULTS / "metrics.json").read_text("utf-8"))
    recommendation = json.loads((RESULTS / "recommendation.json").read_text("utf-8"))
    environment = json.loads((RESULTS / "environment.json").read_text("utf-8"))
    selected = recommendation["selected"]
    with (RESULTS / "qualitative_review.csv").open("r", encoding="utf-8", newline="") as handle:
        reviews = list(csv.DictReader(handle))

    full = next(
        row for row in metrics if row["model_id"] == "blip-base" and row["precision"] == "full"
    )
    memory_gain = 100 * (1 - float(selected["peak_vram_mb"]) / float(full["peak_vram_mb"]))
    category_counts = Counter(row["error_category"] for row in reviews)
    severe_count = sum(int(row["severity_0_to_3"]) >= 2 for row in reviews)

    deck = Presentation()
    deck.slide_width = Inches(13.333)
    deck.slide_height = Inches(7.5)
    deck.core_properties.title = "Prism — VLMs légers et quantification"
    deck.core_properties.author = "Aymane Er-Rachidi; Oussama Essalhi"
    deck.core_properties.subject = "Projet 7 — IA générative visuelle"

    # 1 — Hero
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    set_background(slide, INK)
    blue_orb = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(9.4), Inches(-1.8), Inches(5.8), Inches(5.8)
    )
    blue_orb.fill.solid()
    blue_orb.fill.fore_color.rgb = rgb(BLUE)
    blue_orb.line.fill.background()
    cyan_orb = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(11.7), Inches(2.6), Inches(2.2), Inches(2.2)
    )
    cyan_orb.fill.solid()
    cyan_orb.fill.fore_color.rgb = rgb(CYAN)
    cyan_orb.line.fill.background()
    add_text(
        slide,
        "PROJET 7 · IA GÉNÉRATIVE VISUELLE",
        0.75,
        0.56,
        6.5,
        0.24,
        size=9.5,
        color=CYAN,
        bold=True,
        font="Aptos Mono",
    )
    add_text(
        slide,
        "Que perd un modèle\nquand il devient plus léger ?",
        0.75,
        1.22,
        8.8,
        1.72,
        size=31,
        color=WHITE,
        bold=True,
        font="Aptos Display",
    )
    add_text(
        slide,
        "Deux VLMs · trois précisions · 3 000 prédictions",
        0.78,
        3.15,
        7.2,
        0.35,
        size=16,
        color="CFD9E8",
    )
    stat_card(slide, "54,0 %", "VRAM économisée", 0.78, 4.05, accent=CYAN, dark=True)
    stat_card(slide, "20,898", "BLEU-4 retenu", 3.72, 4.05, accent=CORAL, dark=True)
    stat_card(slide, "240,53 Mo", "VRAM BLIP INT4", 6.66, 4.05, accent=GREEN, dark=True)
    add_text(
        slide,
        "Aymane Er-Rachidi  ·  Oussama Essalhi",
        0.78,
        6.17,
        6.4,
        0.25,
        size=11,
        color=WHITE,
        bold=True,
    )
    add_text(
        slide,
        "Encadrant : Elhassouni Mohamed",
        0.78,
        6.52,
        5.4,
        0.22,
        size=9.5,
        color="A9B6CA",
    )
    add_footer(slide, 1, dark=True)

    # 2 — Question and hypotheses
    slide = base_slide(
        deck,
        2,
        "Question",
        "Réduire la mémoire sans perdre le sens",
    )
    add_panel(slide, 0.72, 1.92, 4.35, 4.62, fill=INK, line=INK)
    add_text(
        slide,
        "QUESTION DE RECHERCHE",
        1.0,
        2.28,
        3.65,
        0.25,
        size=9,
        color=CYAN,
        bold=True,
        font="Aptos Mono",
    )
    add_text(
        slide,
        "Jusqu'où peut-on réduire la précision numérique sans dégrader la fidélité des légendes ?",
        1.0,
        2.76,
        3.63,
        2.15,
        size=22,
        color=WHITE,
        bold=True,
        font="Aptos Display",
    )
    add_text(
        slide,
        "Contrainte : fonctionnement sous 12 Go de VRAM",
        1.0,
        5.68,
        3.6,
        0.35,
        size=11,
        color="C6D1E0",
    )
    hypotheses = [
        ("H1", "INT8", "Moins de VRAM, qualité proche", BLUE),
        ("H2", "INT4", "Gain mémoire maximal, erreurs possibles", CORAL),
        ("H3", "Compromis", "Le meilleur score n'est pas toujours le meilleur système", CYAN),
    ]
    for index, (code, title, body, accent) in enumerate(hypotheses):
        y = 1.92 + index * 1.53
        add_panel(slide, 5.42, y, 7.18, 1.23)
        add_text(
            slide,
            code,
            5.68,
            y + 0.22,
            0.62,
            0.35,
            size=15,
            color=accent,
            bold=True,
            font="Aptos Mono",
        )
        add_text(
            slide,
            title,
            6.45,
            y + 0.18,
            1.7,
            0.34,
            size=16,
            color=INK,
            bold=True,
        )
        add_text(slide, body, 6.45, y + 0.61, 5.72, 0.4, size=12.5, color=MUTED)

    # 3 — Protocol
    slide = base_slide(deck, 3, "Protocole", "Une matrice contrôlée et reproductible")
    stat_card(slide, "500", "images Flickr8k", 0.72, 1.92, accent=BLUE)
    stat_card(slide, "2 × 3", "modèles × précisions", 3.64, 1.92, accent=CORAL)
    stat_card(slide, "3 000", "prédictions", 6.56, 1.92, accent=CYAN)
    stat_card(slide, "seed 42", "split déterministe", 9.48, 1.92, accent=GREEN)
    stages = [
        ("01", "Manifest", "Hash SHA-256 figé"),
        ("02", "Inférence", "Beam 3 · 40 tokens"),
        ("03", "Mesures", "Warm-up exclu"),
        ("04", "Analyse", "BLEU · ROUGE · VRAM"),
    ]
    for index, (number, title, detail) in enumerate(stages):
        x = 0.72 + index * 3.0
        add_panel(slide, x, 3.62, 2.65, 1.72, fill=WHITE, line=LINE)
        add_text(
            slide,
            number,
            x + 0.2,
            3.85,
            0.5,
            0.25,
            size=10,
            color=BLUE,
            bold=True,
            font="Aptos Mono",
        )
        add_text(slide, title, x + 0.2, 4.25, 2.2, 0.35, size=17, bold=True)
        add_text(slide, detail, x + 0.2, 4.76, 2.2, 0.32, size=11, color=MUTED)
        if index < len(stages) - 1:
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.CHEVRON,
                Inches(x + 2.72),
                Inches(4.22),
                Inches(0.32),
                Inches(0.42),
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = rgb(CYAN)
            arrow.line.fill.background()
    add_text(
        slide,
        "Même GPU · mêmes images · mêmes paramètres · reprise sans doublons",
        0.76,
        5.88,
        11.8,
        0.42,
        size=14,
        color=INK,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    # 4 — Engineering
    slide = base_slide(deck, 4, "Ingénierie", "Du chargement d'image aux preuves auditables")
    flow = ["Image", "FastAPI", "Runner", "CaptionEngine", "Artefacts"]
    colors = [CYAN, BLUE, CORAL, GREEN, INK_2]
    for index, (label, color) in enumerate(zip(flow, colors, strict=True)):
        x = 0.72 + index * 2.42
        add_panel(slide, x, 2.0, 2.05, 0.9, fill=color, line=color)
        add_text(
            slide,
            label,
            x + 0.12,
            2.28,
            1.81,
            0.25,
            size=13,
            color=WHITE,
            bold=True,
            align=PP_ALIGN.CENTER,
        )
        if index < len(flow) - 1:
            add_text(slide, "→", x + 2.06, 2.22, 0.36, 0.36, size=18, color=MUTED)
    add_panel(slide, 0.72, 3.38, 5.78, 2.67)
    add_text(
        slide,
        "FIABILITÉ",
        1.0,
        3.68,
        2.0,
        0.25,
        size=9,
        color=BLUE,
        bold=True,
        font="Aptos Mono",
    )
    bullet_list(
        slide,
        [
            "Checkpoint après chaque prédiction",
            "Contrat de reprise et environnement contrôlé",
            "Validation des images et erreurs normalisées",
            "13 tests unitaires et de contrat",
        ],
        1.0,
        4.08,
        5.1,
        1.62,
        size=13,
    )
    add_panel(slide, 6.82, 3.38, 5.78, 2.67, fill=INK, line=INK)
    add_text(
        slide,
        "TRAÇABILITÉ",
        7.12,
        3.68,
        2.2,
        0.25,
        size=9,
        color=CYAN,
        bold=True,
        font="Aptos Mono",
    )
    add_text(
        slide,
        "e78d81ec…",
        7.12,
        4.16,
        4.7,
        0.45,
        size=22,
        color=WHITE,
        bold=True,
        font="Aptos Mono",
    )
    add_text(
        slide,
        "SHA-256 du manifeste Flickr8k",
        7.12,
        4.70,
        4.7,
        0.28,
        size=11,
        color="C6D1E0",
    )
    add_text(
        slide,
        f"{environment.get('gpu', 'Tesla T4')} · CUDA {environment.get('cuda_version', '13.0')}",
        7.12,
        5.30,
        4.7,
        0.3,
        size=13,
        color=CYAN,
        bold=True,
    )

    # 5 — Quality / memory
    slide = base_slide(deck, 5, "Résultats", "La qualité doit être lue avec le coût")
    add_panel(slide, 0.72, 1.88, 8.5, 4.88)
    slide.shapes.add_picture(
        str(RESULTS / "quality_vs_vram.png"),
        Inches(1.02),
        Inches(2.13),
        width=Inches(7.9),
    )
    add_panel(slide, 9.52, 1.88, 3.08, 4.88, fill=INK, line=INK)
    add_text(
        slide,
        "CHOIX FINAL",
        9.82,
        2.22,
        2.42,
        0.25,
        size=9,
        color=CYAN,
        bold=True,
        font="Aptos Mono",
    )
    add_text(
        slide,
        "BLIP\nBase INT4",
        9.82,
        2.70,
        2.42,
        1.0,
        size=24,
        color=WHITE,
        bold=True,
        font="Aptos Display",
    )
    add_text(
        slide,
        f"−{memory_gain:.1f} %",
        9.82,
        4.02,
        2.42,
        0.52,
        size=26,
        color=CYAN,
        bold=True,
    )
    add_text(slide, "VRAM vs FP16", 9.82, 4.58, 2.3, 0.24, size=10, color="C6D1E0")
    add_text(
        slide,
        f"BLEU-4  {float(selected['bleu4']):.3f}\nVRAM  {float(selected['peak_vram_mb']):.2f} Mo",
        9.82,
        5.18,
        2.42,
        0.72,
        size=14,
        color=WHITE,
        bold=True,
    )

    # 6 — Latency
    slide = base_slide(deck, 6, "Performance", "Moins de bits ne signifie pas toujours plus vite")
    add_panel(slide, 0.72, 1.88, 8.5, 4.88)
    slide.shapes.add_picture(
        str(RESULTS / "latency_boxplot.png"),
        Inches(1.02),
        Inches(2.14),
        width=Inches(7.9),
    )
    add_panel(slide, 9.52, 1.88, 3.08, 2.15, fill=CORAL, line=CORAL)
    add_text(slide, "× 3,2", 9.82, 2.22, 2.4, 0.55, size=27, color=WHITE, bold=True)
    add_text(
        slide,
        "BLIP INT8 plus lent\nque BLIP FP16",
        9.82,
        2.88,
        2.42,
        0.62,
        size=13,
        color=WHITE,
        bold=True,
    )
    add_panel(slide, 9.52, 4.30, 3.08, 2.46, fill=WHITE, line=LINE)
    add_text(
        slide,
        "À RETENIR",
        9.82,
        4.62,
        2.4,
        0.25,
        size=9,
        color=BLUE,
        bold=True,
        font="Aptos Mono",
    )
    add_text(
        slide,
        "La quantification optimise d'abord la mémoire. "
        "Le gain de vitesse dépend du modèle, du noyau et du GPU.",
        9.82,
        5.07,
        2.35,
        1.18,
        size=12.5,
        color=INK,
    )

    # 7 — Human review
    slide = base_slide(
        deck, 7, "Analyse qualitative", "Les moyennes cachent les erreurs importantes"
    )
    add_panel(slide, 0.72, 1.88, 5.05, 4.88, fill=INK, line=INK)
    add_text(
        slide,
        "30",
        1.05,
        2.25,
        2.1,
        0.76,
        size=38,
        color=CYAN,
        bold=True,
        font="Aptos Display",
    )
    add_text(
        slide,
        "cas de désaccord\nrevus humainement",
        1.05,
        3.02,
        3.85,
        0.73,
        size=18,
        color=WHITE,
        bold=True,
    )
    add_text(
        slide,
        f"{severe_count}",
        1.05,
        4.20,
        1.1,
        0.52,
        size=26,
        color=CORAL,
        bold=True,
    )
    add_text(
        slide,
        "cas de sévérité 2 ou 3",
        2.05,
        4.32,
        2.75,
        0.3,
        size=11.5,
        color="D5DEEA",
        bold=True,
    )
    add_text(
        slide,
        "L'export LoRA reste marqué « revue humaine requise ».",
        1.05,
        5.32,
        3.95,
        0.78,
        size=13,
        color="D5DEEA",
    )
    add_panel(slide, 6.08, 1.88, 6.52, 4.88)
    add_text(
        slide,
        "ERREURS DOMINANTES",
        6.42,
        2.22,
        2.8,
        0.24,
        size=9,
        color=BLUE,
        bold=True,
        font="Aptos Mono",
    )
    category_labels = [
        ("Action", category_counts.get("action", 0), BLUE),
        ("Objet", category_counts.get("object", 0), CORAL),
        ("Comptage", category_counts.get("counting", 0), CYAN),
        ("Spatial", category_counts.get("spatial", 0), GREEN),
        ("Attribut", category_counts.get("attribute", 0), MUTED),
    ]
    maximum = max(count for _, count, _ in category_labels)
    for index, (label, count, color) in enumerate(category_labels):
        y = 2.72 + index * 0.62
        add_text(slide, label, 6.42, y, 1.05, 0.24, size=11, color=INK, bold=True)
        add_panel(
            slide,
            7.58,
            y + 0.02,
            3.65,
            0.22,
            fill=PAPER,
            line=PAPER,
            radius=MSO_SHAPE.RECTANGLE,
        )
        bar_width = 3.65 * count / maximum
        add_panel(
            slide,
            7.58,
            y + 0.02,
            bar_width,
            0.22,
            fill=color,
            line=color,
            radius=MSO_SHAPE.RECTANGLE,
        )
        add_text(
            slide,
            str(count),
            11.46,
            y - 0.01,
            0.42,
            0.26,
            size=11,
            color=INK,
            bold=True,
            align=PP_ALIGN.RIGHT,
        )
    add_text(
        slide,
        "Exemples : saut décrit comme déplacement · monocycle confondu avec vélo · "
        "personnes omises.",
        6.42,
        6.10,
        5.62,
        0.42,
        size=11.5,
        color=MUTED,
    )

    # 8 — Conclusion
    slide = base_slide(
        deck,
        8,
        "Conclusion",
        "Un choix mesuré, reproductible et révisable",
        dark=True,
    )
    add_text(
        slide,
        "BLIP Base\nINT4",
        0.78,
        2.02,
        4.2,
        1.25,
        size=34,
        color=WHITE,
        bold=True,
        font="Aptos Display",
    )
    add_text(
        slide,
        "Meilleur compromis observé",
        0.78,
        3.40,
        4.2,
        0.36,
        size=15,
        color=CYAN,
        bold=True,
    )
    stat_card(slide, "20,898", "BLEU-4", 5.08, 2.00, accent=CYAN, dark=True)
    stat_card(slide, "240,53 Mo", "VRAM de pic", 8.02, 2.00, accent=GREEN, dark=True)
    add_panel(slide, 5.08, 3.52, 5.64, 2.42, fill=INK_2, line=INK_2)
    bullet_list(
        slide,
        [
            "54,0 % de VRAM en moins que BLIP FP16",
            "Qualité lexicale comparable",
            "Validation humaine obligatoire avant une LoRA",
        ],
        5.38,
        3.88,
        5.05,
        1.65,
        size=14,
        color=WHITE,
    )
    add_text(
        slide,
        "Aymane Er-Rachidi · Oussama Essalhi",
        0.78,
        5.45,
        4.05,
        0.28,
        size=11,
        color=WHITE,
        bold=True,
    )
    add_text(
        slide,
        "Encadrant : Elhassouni Mohamed",
        0.78,
        5.85,
        4.05,
        0.26,
        size=10,
        color="A9B6CA",
    )
    add_text(
        slide,
        "Questions ?",
        0.78,
        6.45,
        3.5,
        0.42,
        size=20,
        color=CORAL,
        bold=True,
    )

    deck.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    print(build())
