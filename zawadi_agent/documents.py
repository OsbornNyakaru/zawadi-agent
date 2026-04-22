"""Helpers for generating proposal-related documents."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

from .config import get_generated_docs_dir


def _sanitize_filename(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value.strip().lower())
    return cleaned.strip("_") or "client"


def _make_header_row_bold(table) -> None:
    for cell in table.rows[0].cells:
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.bold = True


def build_market_analysis_document(
    *,
    client_name: str,
    project_type: str,
    current_market_price_low: int,
    current_market_price_high: int,
    proposed_price: int,
    competitor_prices: str,
    market_trends: str,
    projected_monthly_clients: int,
    projected_annual_revenue: int,
    analysis_notes: str,
) -> Path:
    """Create and save a market analysis document."""

    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    title = doc.add_heading("Market Price Analysis and Projected Returns", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_run = subtitle.add_run(f"Prepared for: {client_name}")
    subtitle_run.font.size = Pt(14)
    subtitle_run.font.color.rgb = RGBColor(0x44, 0x72, 0xC4)

    date_paragraph = doc.add_paragraph()
    date_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_run = date_paragraph.add_run(
        f"Date: {datetime.now().strftime('%B %d, %Y')}"
    )
    date_run.font.size = Pt(11)
    date_run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph("")

    doc.add_heading("1. Project Overview", level=1)
    doc.add_paragraph(
        f"This report provides a market analysis for {project_type} services "
        "in the Kenyan creative industry, prepared by Zawadi Designs."
    )

    doc.add_heading("2. Current Market Pricing", level=1)
    doc.add_paragraph(
        f"Based on current market research, {project_type} services in Kenya "
        f"typically range from KES {current_market_price_low:,} to "
        f"KES {current_market_price_high:,}."
    )

    pricing_table = doc.add_table(rows=4, cols=2)
    pricing_table.style = "Light Shading Accent 1"
    pricing_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    pricing_table.rows[0].cells[0].text = "Metric"
    pricing_table.rows[0].cells[1].text = "Value (KES)"
    _make_header_row_bold(pricing_table)

    pricing_rows = [
        ("Market Low", f"KES {current_market_price_low:,}"),
        ("Market High", f"KES {current_market_price_high:,}"),
        ("Zawadi Price", f"KES {proposed_price:,}"),
    ]
    for row_index, (label, value) in enumerate(pricing_rows, start=1):
        pricing_table.rows[row_index].cells[0].text = label
        pricing_table.rows[row_index].cells[1].text = value

    doc.add_paragraph("")

    doc.add_heading("3. Competitor Analysis", level=1)
    doc.add_paragraph(competitor_prices)

    doc.add_heading("4. Market Trends", level=1)
    doc.add_paragraph(market_trends)

    doc.add_heading("5. Projected Returns", level=1)
    returns_table = doc.add_table(rows=4, cols=2)
    returns_table.style = "Light Shading Accent 1"
    returns_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    returns_table.rows[0].cells[0].text = "Projection"
    returns_table.rows[0].cells[1].text = "Estimate"
    _make_header_row_bold(returns_table)

    monthly_revenue = proposed_price * projected_monthly_clients
    projection_rows = [
        ("Monthly Clients", str(projected_monthly_clients)),
        ("Monthly Revenue", f"KES {monthly_revenue:,}"),
        ("Annual Revenue", f"KES {projected_annual_revenue:,}"),
    ]
    for row_index, (label, value) in enumerate(projection_rows, start=1):
        returns_table.rows[row_index].cells[0].text = label
        returns_table.rows[row_index].cells[1].text = value

    doc.add_paragraph("")

    doc.add_heading("6. Analysis and Recommendations", level=1)
    doc.add_paragraph(analysis_notes)

    doc.add_paragraph("")
    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer.add_run("Zawadi Designs | Market Intelligence Report")
    footer_run.font.size = Pt(9)
    footer_run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
    footer_run.font.italic = True

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = (
        f"market_analysis_{_sanitize_filename(client_name)}_{timestamp}.docx"
    )
    output_path = get_generated_docs_dir() / file_name
    doc.save(output_path)
    return output_path.resolve()
