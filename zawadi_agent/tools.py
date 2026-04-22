"""ADK tool implementations for the Zawadi agent."""

from __future__ import annotations

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from ddgs import DDGS

from .config import get_smtp_config
from .documents import build_market_analysis_document


def _ensure_positive_int(value: int, field_name: str) -> None:
    if value <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")


def draft_proposal(
    client_name: str,
    project_type: str,
    budget_kes: int,
    deadline: str,
) -> dict:
    """Draft a freelance proposal for a client."""

    try:
        _ensure_positive_int(budget_kes, "budget_kes")
    except ValueError as exc:
        return {"status": "error", "message": str(exc)}

    proposal = (
        f"Hi {client_name},\n\n"
        f"Thanks for reaching out about your {project_type} project. "
        "Based on what you shared, here is what I propose:\n\n"
        f"- Scope: Full {project_type}, with two rounds of revisions.\n"
        f"- Budget: KES {budget_kes:,} (50% deposit to start, 50% on delivery).\n"
        f"- Timeline: Delivery by {deadline}.\n"
        "- Deliverables: Source files and export-ready assets.\n\n"
        "If that works for you, I can send over the contract and next steps.\n\n"
        "Zawadi"
    )
    return {
        "status": "draft_ready",
        "client": client_name,
        "proposal_text": proposal,
    }


def search_web(query: str, max_results: int = 5) -> dict:
    """Search the web for market context and other public information."""

    if not query.strip():
        return {"status": "error", "message": "Search query cannot be empty."}

    max_results = max(1, min(max_results, 10))

    try:
        with DDGS() as ddgs:
            raw_results = list(ddgs.text(query, max_results=max_results))
    except Exception as exc:
        return {"status": "error", "message": f"Search failed: {exc}"}

    if not raw_results:
        return {"status": "no_results", "message": f"No results found for: {query}"}

    formatted_results = [
        {
            "title": result.get("title", ""),
            "snippet": result.get("body", ""),
            "url": result.get("href", ""),
        }
        for result in raw_results
    ]

    return {
        "status": "success",
        "query": query,
        "result_count": len(formatted_results),
        "results": formatted_results,
    }


def create_market_analysis_doc(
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
) -> dict:
    """Generate a market analysis .docx file for Zawadi."""

    try:
        for field_name, value in (
            ("current_market_price_low", current_market_price_low),
            ("current_market_price_high", current_market_price_high),
            ("proposed_price", proposed_price),
            ("projected_monthly_clients", projected_monthly_clients),
            ("projected_annual_revenue", projected_annual_revenue),
        ):
            _ensure_positive_int(value, field_name)
    except ValueError as exc:
        return {"status": "error", "message": str(exc)}

    if current_market_price_high < current_market_price_low:
        return {
            "status": "error",
            "message": (
                "current_market_price_high must be greater than or equal to "
                "current_market_price_low."
            ),
        }

    try:
        output_path = build_market_analysis_document(
            client_name=client_name,
            project_type=project_type,
            current_market_price_low=current_market_price_low,
            current_market_price_high=current_market_price_high,
            proposed_price=proposed_price,
            competitor_prices=competitor_prices,
            market_trends=market_trends,
            projected_monthly_clients=projected_monthly_clients,
            projected_annual_revenue=projected_annual_revenue,
            analysis_notes=analysis_notes,
        )
    except Exception as exc:
        return {
            "status": "error",
            "message": f"Failed to create document: {exc}",
        }

    return {
        "status": "success",
        "message": f"Document created successfully: {output_path.name}",
        "file_path": str(output_path),
        "filename": output_path.name,
        "sections": [
            "Project Overview",
            "Current Market Pricing",
            "Competitor Analysis",
            "Market Trends",
            "Projected Returns",
            "Analysis and Recommendations",
        ],
    }


def send_email(recipient_email: str, subject: str, body: str) -> dict:
    """Send an approved email draft via SMTP."""

    smtp_config = get_smtp_config()
    if not smtp_config.is_configured:
        return {
            "status": "error",
            "message": (
                "Email is not configured. Set SENDER_EMAIL and "
                "SENDER_APP_PASSWORD in .env."
            ),
        }

    message = MIMEMultipart()
    message["From"] = smtp_config.sender_email
    message["To"] = recipient_email
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(smtp_config.host, smtp_config.port) as server:
            if smtp_config.use_tls:
                server.starttls()
            server.login(smtp_config.sender_email, smtp_config.sender_password)
            server.send_message(message)
    except Exception as exc:
        return {
            "status": "error",
            "message": f"Failed to send email: {exc}",
        }

    return {
        "status": "sent",
        "message": f"Email successfully sent to {recipient_email}",
        "subject": subject,
    }


__all__ = [
    "create_market_analysis_doc",
    "draft_proposal",
    "search_web",
    "send_email",
]
