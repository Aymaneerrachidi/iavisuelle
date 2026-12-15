from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PRISM_BLUE = "#315EFB"
PRISM_CYAN = "#36C8D8"
PRISM_CORAL = "#F26B5E"
PRISM_INK = "#101A2B"
PRISM_MUTED = "#617086"
PRISM_PAPER = "#F3F6F8"


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text("utf-8"))


def _format_number(value: Any, digits: int = 2) -> str:
    if value is None or value == "":
        return "—"
    return f"{float(value):,.{digits}f}".replace(",", " ")


def _result_context(
    output_dir: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    metrics = _load_json(output_dir / "metrics.json")
    recommendation = _load_json(output_dir / "recommendation.json")
    environment_path = output_dir / "environment.json"
    environment = _load_json(environment_path) if environment_path.exists() else {}
    return metrics, recommendation, environment


def _discussion(metrics: list[dict[str, Any]], recommendation: dict[str, Any]) -> list[str]:
    selected = recommendation["selected"]
    full = next(
        (
            row
            for row in metrics
            if row["model_id"] == selected["model_id"] and row["precision"] == "full"
        ),
        None,
    )
    statements = [
        (
            f"La règle préenregistrée recommande {selected['model_id']} en "
            f"{selected['precision']} : BLEU-4 {_format_number(selected.get('bleu4'))}, "
            f"ROUGE-L {_format_number(selected.get('rouge_l'))}, "
            f"VRAM {_format_number(selected.get('peak_vram_mb'))} Mo."
        )
    ]
    if full and selected["precision"] != "full" and full.get("peak_vram_mb"):
        memory_change = (
            100
            * (float(selected["peak_vram_mb"]) - float(full["peak_vram_mb"]))
            / float(full["peak_vram_mb"])
        )
        quality_change = (
            float(selected["bleu4"]) - float(full["bleu4"])
            if selected.get("bleu4") is not None and full.get("bleu4") is not None
            else None
        )
        statements.append(
            f"Par rapport au FP16 du même modèle, la VRAM varie de {memory_change:+.1f} %"
            + (
                f" et BLEU-4 de {quality_change:+.2f} point(s)."
                if quality_change is not None
                else "."
            )
        )
    statements.append(
        "Les métriques lexicales ne suffisent pas : la grille qualitative et la revue humaine "
        "doivent confirmer les erreurs d’objet, d’action, de comptage et d’attribut sensible."
    )
    return statements


def build_report_pdf(output_dir: Path, *, author: str) -> Path:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        Image,
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    metrics, recommendation, environment = _result_context(output_dir)
    selected = recommendation["selected"]
    report_path = output_dir / "Prism_rapport_final.pdf"
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="PrismTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=28,
            leading=31,
            textColor=colors.HexColor(PRISM_INK),
            spaceAfter=18,
        )
    )
    styles.add(
        ParagraphStyle(
            name="PrismHeading",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=21,
            textColor=colors.HexColor(PRISM_BLUE),
            spaceAfter=10,
        )
    )
    styles.add(
        ParagraphStyle(
            name="PrismBody",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor(PRISM_INK),
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="PrismCenter",
            parent=styles["PrismBody"],
            alignment=TA_CENTER,
            textColor=colors.HexColor(PRISM_MUTED),
        )
    )

    def footer(canvas: Any, document: Any) -> None:
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#CCD5DF"))
        canvas.line(2 * cm, 1.35 * cm, A4[0] - 2 * cm, 1.35 * cm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor(PRISM_MUTED))
        canvas.drawString(2 * cm, 0.9 * cm, "PRISM · Projet 7 · IA générative visuelle")
        canvas.drawRightString(A4[0] - 2 * cm, 0.9 * cm, str(document.page))
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(report_path),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.7 * cm,
        bottomMargin=1.7 * cm,
        title="Prism — impact de la quantification sur deux VLMs légers",
        author=author,
    )
    story: list[Any] = []

    # Page 1 — cover and abstract
    story.extend(
        [
            Spacer(1, 1.7 * cm),
            Paragraph("PROJET 7 · IA GÉNÉRATIVE VISUELLE", styles["PrismCenter"]),
            Spacer(1, 0.7 * cm),
            Paragraph(
                "Prism : impact de la quantification sur deux VLMs légers de légendage",
                styles["PrismTitle"],
            ),
            Paragraph(f"{author} · Année universitaire 2026–2027", styles["PrismCenter"]),
            Spacer(1, 1.5 * cm),
            Paragraph("Résumé", styles["PrismHeading"]),
            Paragraph(
                "Nous comparons BLIP Base et GIT Base sur 500 images Flickr8k, en FP16, "
                "INT8 et INT4. Prism applique le même décodage aux six configurations, exclut "
                "le warm-up des mesures et conserve chaque prédiction. La qualité est mesurée "
                "par BLEU-4 et ROUGE-L ; le coût par la latence, la RAM et la VRAM.",
                styles["PrismBody"],
            ),
            Paragraph(
                f"Résultat principal : {selected['model_id']} / {selected['precision']} est la "
                f"configuration recommandée selon la règle qualité-mémoire préenregistrée.",
                styles["PrismBody"],
            ),
            Spacer(1, 1.2 * cm),
            Paragraph(
                "Question : jusqu’où peut-on réduire la précision numérique sans perdre la "
                "fidélité des légendes ?",
                styles["PrismCenter"],
            ),
            PageBreak(),
        ]
    )

    # Page 2 — problem and models
    story.extend(
        [
            Paragraph("1. Problématique et modèles", styles["PrismHeading"]),
            Paragraph(
                "Les VLMs transforment une image en texte, mais leur mémoire limite leur usage "
                "sur des GPU accessibles. La quantification réduit le nombre de bits par poids. "
                "Notre étude teste si ces économies modifient la description produite.",
                styles["PrismBody"],
            ),
            Paragraph(
                "H1 — INT8 réduit la VRAM avec une faible perte de qualité. H2 — INT4 offre le "
                "gain mémoire maximal mais augmente les erreurs. H3 — le meilleur score lexical "
                "n’est pas nécessairement le meilleur compromis opérationnel.",
                styles["PrismBody"],
            ),
            Table(
                [
                    ["Modèle", "Architecture", "Paramètres", "Modes"],
                    [
                        "BLIP Base",
                        "Encodeur vision + décodeur texte",
                        "≈247 M",
                        "FP16 / INT8 / INT4",
                    ],
                    [
                        "GIT Base",
                        "Transformeur génératif image-texte",
                        "≈177 M",
                        "FP16 / INT8 / INT4",
                    ],
                ],
                colWidths=[3.2 * cm, 6.2 * cm, 2.4 * cm, 3.5 * cm],
                style=TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRISM_INK)),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCD5DF")),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        (
                            "ROWBACKGROUNDS",
                            (0, 1),
                            (-1, -1),
                            [colors.white, colors.HexColor(PRISM_PAPER)],
                        ),
                        ("LEFTPADDING", (0, 0), (-1, -1), 6),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                        ("TOPPADDING", (0, 0), (-1, -1), 7),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                    ]
                ),
            ),
            Spacer(1, 0.6 * cm),
            Paragraph(
                "Les poids publics sont utilisés sans fine-tuning. INT4 emploie NF4 avec calcul "
                "float16. Cette stratégie respecte le budget : l’usage VRAM mesuré, et non la "
                "capacité physique du GPU, doit rester sous 12 Go.",
                styles["PrismBody"],
            ),
            PageBreak(),
        ]
    )

    # Page 3 — data and protocol
    story.extend(
        [
            Paragraph("2. Données et protocole reproductible", styles["PrismHeading"]),
            Paragraph(
                "Flickr8k associe cinq légendes humaines à chaque photographie. Le script de "
                "préparation construit un manifeste déterministe (seed 42), conserve sa somme "
                "SHA-256 et sélectionne les mêmes 500 images pour les six configurations.",
                styles["PrismBody"],
            ),
            Table(
                [
                    ["Variable contrôlée", "Valeur"],
                    ["Images", "500, identiques pour chaque configuration"],
                    ["Décodage", "beam search = 3 ; max nouveaux tokens = 40"],
                    ["Warm-up", "1 image par configuration, résultat exclu"],
                    ["Qualité", "BLEU-4 et ROUGE-L contre cinq références"],
                    ["Coût", "moyenne/p95 latence, RAM, VRAM de pic"],
                    ["Reprise", "CSV ajouté ligne par ligne ; clés déjà faites ignorées"],
                ],
                colWidths=[5 * cm, 10.2 * cm],
                style=TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRISM_BLUE)),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCD5DF")),
                        ("FONTSIZE", (0, 0), (-1, -1), 9),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        (
                            "ROWBACKGROUNDS",
                            (0, 1),
                            (-1, -1),
                            [colors.white, colors.HexColor(PRISM_PAPER)],
                        ),
                        ("PADDING", (0, 0), (-1, -1), 7),
                    ]
                ),
            ),
            Spacer(1, 0.5 * cm),
            Paragraph(
                f"Matériel observé : {environment.get('gpu', 'non renseigné')} ; CUDA "
                f"{environment.get('cuda_version', '—')} ; Python "
                f"{str(environment.get('python', '—')).split()[0]}. Commit : "
                f"{environment.get('git_commit', '—')}.",
                styles["PrismBody"],
            ),
            PageBreak(),
        ]
    )

    # Page 4 — metrics table and quality plot
    table_rows = [["Modèle", "Précision", "BLEU-4", "ROUGE-L", "p95 ms", "VRAM Mo"]]
    for metric in metrics:
        table_rows.append(
            [
                metric["model_id"],
                metric["precision"],
                _format_number(metric.get("bleu4")),
                _format_number(metric.get("rouge_l")),
                _format_number(metric.get("p95_latency_ms")),
                _format_number(metric.get("peak_vram_mb")),
            ]
        )
    story.extend(
        [
            Paragraph("3. Résultats quantitatifs", styles["PrismHeading"]),
            Table(
                table_rows,
                colWidths=[3.2 * cm, 2.2 * cm, 2.2 * cm, 2.2 * cm, 2.5 * cm, 2.6 * cm],
                style=TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(PRISM_INK)),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCD5DF")),
                        ("FONTSIZE", (0, 0), (-1, -1), 8),
                        ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
                        (
                            "ROWBACKGROUNDS",
                            (0, 1),
                            (-1, -1),
                            [colors.white, colors.HexColor(PRISM_PAPER)],
                        ),
                        ("PADDING", (0, 0), (-1, -1), 5),
                    ]
                ),
            ),
            Spacer(1, 0.35 * cm),
            Image(str(output_dir / "quality_vs_vram.png"), width=15.2 * cm, height=9.3 * cm),
            PageBreak(),
        ]
    )

    # Page 5 — latency and interpretation
    story.extend(
        [
            Paragraph("4. Vitesse, mémoire et compromis", styles["PrismHeading"]),
            Image(str(output_dir / "latency_boxplot.png"), width=15.2 * cm, height=8.4 * cm),
            Spacer(1, 0.35 * cm),
            *[
                Paragraph(statement, styles["PrismBody"])
                for statement in _discussion(metrics, recommendation)
            ],
            PageBreak(),
        ]
    )

    # Page 6 — qualitative examples
    story.extend(
        [
            Paragraph("5. Analyse qualitative", styles["PrismHeading"]),
            Paragraph(
                "La figure sélectionne les images ayant le plus de formulations distinctes. "
                "Elle sert à cibler la revue humaine, pas à déclarer automatiquement une erreur.",
                styles["PrismBody"],
            ),
            Image(str(output_dir / "qualitative_grid.png"), width=15.2 * cm, height=20.2 * cm),
            PageBreak(),
        ]
    )

    # Page 7 — ethics, conclusion, references
    story.extend(
        [
            Paragraph("6. Limites, éthique et conclusion", styles["PrismHeading"]),
            Paragraph(
                "BLEU et ROUGE favorisent le recouvrement lexical et peuvent pénaliser une "
                "paraphrase correcte. Flickr8k est ancien, anglophone et centré sur certaines "
                "scènes photographiques. Les temps sont propres au GPU testé.",
                styles["PrismBody"],
            ),
            Paragraph(
                "Une légende fluide peut halluciner un objet, un nombre, une action ou un attribut "
                "personnel. L’export LoRA est donc marqué needs_human_review=true. Il ne devient "
                "une vérité terrain qu’après validation humaine.",
                styles["PrismBody"],
            ),
            Paragraph("Conclusion", styles["PrismHeading"]),
            Paragraph(
                f"Sous la règle annoncée, {selected['model_id']} / {selected['precision']} offre "
                "le meilleur compromis observé. Prism rend ce choix auditable grâce au manifeste "
                "figé, aux prédictions exportées, aux métriques et aux versions logicielles.",
                styles["PrismBody"],
            ),
            Paragraph("Références", styles["PrismHeading"]),
            Paragraph(
                "1. Li et al., BLIP, ICML 2022.<br/>"
                "2. Wang et al., GIT, 2022.<br/>"
                "3. Hodosh et al., Flickr8k, JAIR 2013.<br/>"
                "4. Papineni et al., BLEU, ACL 2002.<br/>"
                "5. Lin, ROUGE, 2004.",
                styles["PrismBody"],
            ),
            Spacer(1, 0.5 * cm),
            Paragraph(
                "Artefacts : predictions.csv · metrics.csv · qualitative_review.csv · "
                "lora_captions_review_required.jsonl · environment.json",
                styles["PrismCenter"],
            ),
        ]
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return report_path


def build_defense_deck(output_dir: Path, *, author: str) -> Path:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt

    metrics, recommendation, environment = _result_context(output_dir)
    selected = recommendation["selected"]
    deck_path = output_dir / "Prism_soutenance_10min.pptx"
    presentation = Presentation()
    presentation.slide_width = Inches(13.333)
    presentation.slide_height = Inches(7.5)

    def rgb(hex_color: str) -> RGBColor:
        value = hex_color.lstrip("#")
        return RGBColor(  # type: ignore[no-untyped-call]
            int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)
        )

    def base_slide(title: str, eyebrow: str) -> Any:
        slide = presentation.slides.add_slide(presentation.slide_layouts[6])
        background = slide.background.fill
        background.solid()
        background.fore_color.rgb = rgb(PRISM_PAPER)
        eyebrow_box = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), Inches(11.8), Inches(0.3))
        eyebrow_frame = eyebrow_box.text_frame
        eyebrow_frame.text = eyebrow.upper()
        eyebrow_frame.paragraphs[0].font.name = "Aptos Mono"
        eyebrow_frame.paragraphs[0].font.size = Pt(10)
        eyebrow_frame.paragraphs[0].font.bold = True
        eyebrow_frame.paragraphs[0].font.color.rgb = rgb(PRISM_BLUE)
        title_box = slide.shapes.add_textbox(Inches(0.7), Inches(0.88), Inches(11.9), Inches(0.75))
        title_frame = title_box.text_frame
        title_frame.text = title
        title_frame.paragraphs[0].font.name = "Aptos Display"
        title_frame.paragraphs[0].font.size = Pt(29)
        title_frame.paragraphs[0].font.bold = True
        title_frame.paragraphs[0].font.color.rgb = rgb(PRISM_INK)
        footer = slide.shapes.add_textbox(Inches(0.7), Inches(7.08), Inches(11.8), Inches(0.2))
        footer.text_frame.text = "PRISM / VLM LAB"
        footer.text_frame.paragraphs[0].font.size = Pt(8)
        footer.text_frame.paragraphs[0].font.color.rgb = rgb(PRISM_MUTED)
        return slide

    def add_bullets(slide: Any, bullets: list[str], *, x: float = 0.9, y: float = 1.9) -> None:
        box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(11.4), Inches(4.7))
        frame = box.text_frame
        frame.clear()
        for index, bullet in enumerate(bullets):
            paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
            paragraph.text = bullet
            paragraph.font.name = "Aptos"
            paragraph.font.size = Pt(22)
            paragraph.font.color.rgb = rgb(PRISM_INK)
            paragraph.space_after = Pt(16)
            paragraph.level = 0

    # 1. Hook
    slide = base_slide("Que perd un modèle quand il devient plus léger ?", "Projet 7")
    add_bullets(
        slide,
        [
            "Deux VLMs légers · trois précisions · les mêmes 500 images",
            "Qualité, vitesse et mémoire mesurées ensemble",
            f"Recommandation finale : {selected['model_id']} / {selected['precision']}",
        ],
        y=2.05,
    )
    # 2. Question
    slide = base_slide("Une économie mémoire n’est utile que si le sens reste juste", "Question")
    add_bullets(
        slide,
        [
            "H1 · INT8 réduit la VRAM avec une faible perte de qualité",
            "H2 · INT4 économise davantage mais augmente les erreurs",
            "H3 · le meilleur score n’est pas forcément le meilleur système",
        ],
    )
    # 3. Protocol
    slide = base_slide("Une matrice contrôlée de 3 000 prédictions", "Protocole")
    add_bullets(
        slide,
        [
            "BLIP Base + GIT Base × FP16 + INT8 + INT4",
            "500 images Flickr8k · cinq références · seed 42",
            "Beam search 3 · 40 tokens · warm-up exclu · reprise automatique",
        ],
    )
    # 4. Engineering
    slide = base_slide("Du manifest aux résultats auditables", "Ingénierie")
    add_bullets(
        slide,
        [
            "FastAPI + worker mono-GPU + SQLite pour la démonstration",
            "Runner autonome CSV pour les expériences longues",
            "Chaque ligne est persistée immédiatement ; un run interrompu reprend",
            "Tests locaux, Docker, contrats d’API et limites de fichiers",
        ],
    )
    # 5. Quality chart
    slide = base_slide("La qualité doit être lue avec le coût", "Résultats")
    slide.shapes.add_picture(
        str(output_dir / "quality_vs_vram.png"), Inches(1.25), Inches(1.65), width=Inches(10.8)
    )
    # 6. Latency chart
    slide = base_slide("La quantification change aussi la distribution des temps", "Performance")
    slide.shapes.add_picture(
        str(output_dir / "latency_boxplot.png"), Inches(1.2), Inches(1.65), width=Inches(10.9)
    )
    # 7. Qualitative
    slide = base_slide("Les moyennes cachent les erreurs importantes", "Analyse qualitative")
    slide.shapes.add_picture(
        str(output_dir / "qualitative_grid.png"), Inches(2.0), Inches(1.55), height=Inches(5.25)
    )
    # 8. Conclusion
    slide = base_slide("Un choix mesuré, reproductible et révisable", "Conclusion")
    add_bullets(
        slide,
        [
            f"Choix : {selected['model_id']} / {selected['precision']}",
            f"BLEU-4 {_format_number(selected.get('bleu4'))} · VRAM {_format_number(selected.get('peak_vram_mb'))} Mo",
            "L’export LoRA reste marqué “revue humaine requise”",
            f"Environnement : {environment.get('gpu', 'GPU non renseigné')} · code et données versionnés",
        ],
    )

    for slide in presentation.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for paragraph in shape.text_frame.paragraphs:
                paragraph.alignment = paragraph.alignment or PP_ALIGN.LEFT
    presentation.save(str(deck_path))
    return deck_path


def write_speaker_notes(output_dir: Path) -> Path:
    notes = """# Notes de soutenance — 10 minutes

## Slide 1 — 0:00 à 1:00
Présenter le problème : les légendes automatiques peuvent accélérer la création d’un corpus LoRA, mais une phrase fluide peut être fausse. Annoncer la comparaison 2 × 3 × 500.

## Slide 2 — 1:00 à 2:00
Expliquer les trois hypothèses. Définir simplement FP16, INT8 et INT4. Insister sur le compromis, pas sur un classement abstrait.

## Slide 3 — 2:00 à 3:10
Décrire Flickr8k, les cinq références, la seed, les paramètres identiques et le warm-up exclu. Dire que chaque configuration voit exactement les mêmes images.

## Slide 4 — 3:10 à 4:20
Montrer l’architecture : dashboard pour la démonstration, runner CSV pour le benchmark long, persistance et reprise. Mentionner les tests et la limite de 12 Go.

## Slide 5 — 4:20 à 5:40
Lire le graphique qualité-mémoire. Donner les deux chiffres qui justifient le choix recommandé. Ne pas lire tout le tableau.

## Slide 6 — 5:40 à 6:50
Comparer médiane, dispersion et p95. Expliquer pourquoi le premier passage est exclu.

## Slide 7 — 6:50 à 8:10
Montrer deux succès et deux erreurs. Distinguer erreur d’objet, d’action, de comptage ou attribut sensible. Rappeler que BLEU/ROUGE ne voient pas tout.

## Slide 8 — 8:10 à 9:15
Formuler la recommandation, sa limite et l’usage prévu. Dire que le JSONL LoRA exige une validation humaine.

## Démo — 9:15 à 10:00
Charger une image, générer une légende, ouvrir un run terminé et exporter le CSV. Garder une capture vidéo de secours si le réseau échoue.

## Questions probables
- Pourquoi pas CLIPScore ? Extension utile, mais BLEU/ROUGE + revue humaine suffisent au protocole actuel.
- Pourquoi Flickr8k ? Taille compatible avec le budget, cinq références et benchmark classique.
- Pourquoi un seul GPU ? Comparabilité des mesures et contrainte du projet.
- Peut-on utiliser les légendes directement pour LoRA ? Non : elles sont des pré-annotations à valider.
"""
    path = output_dir / "SPEAKER_NOTES.md"
    path.write_text(notes, encoding="utf-8")
    return path
