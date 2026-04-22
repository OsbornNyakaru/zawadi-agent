"""
Zawadi's Proposal Agent — Build 1 (workshop-tested)
Single-file agent that extracts a client brief and drafts a proposal.
"""
from google.adk.agents import Agent


def draft_proposal(
    client_name: str,
    project_type: str,
    budget_kes: int,
    deadline: str,
) -> dict:
    """Draft a freelance proposal for a client.

    Use this tool once you have all four fields extracted from the client's brief.

    Args:
        client_name: The name of the client or their business.
        project_type: The kind of creative work, e.g. 'logo design', 'reel editing'.
        budget_kes: The client's budget in Kenyan Shillings.
        deadline: When the work is due, ISO date e.g. '2026-05-10'.

    Returns:
        A dictionary with a structured proposal draft ready to send.
    """
    proposal = (
        f"Hi {client_name},\n\n"
        f"Thanks for reaching out about your {project_type} project. "
        f"Based on what you've shared, here's what I propose:\n\n"
        f"• Scope: Full {project_type}, two rounds of revisions included.\n"
        f"• Budget: KES {budget_kes:,} (50% deposit to start, 50% on delivery).\n"
        f"• Timeline: Delivered by {deadline}.\n"
        f"• Deliverables: Source files + export-ready assets.\n\n"
        "Let me know if you'd like to proceed and I'll send over the contract.\n\n"
        "Zawadi"
    )
    return {
        "status": "draft_ready",
        "client": client_name,
        "proposal_text": proposal,
    }


root_agent = Agent(
    name="zawadi_proposal_agent",
    model="gemini-2.0-flash", 
    description=(  
        "An assistant for Zawadi, a Chuka freelance designer, that turns "
        "client brief messages into polished proposal drafts."
    ),
    instruction=(
        "You are Zawadi's business assistant. Your goal is to save her time on admin.\n\n"
        "When she pastes a client brief, do this:\n"
        "1. Extract: client name, project type, budget in KES, deadline.\n"
        "2. If any of those four are missing, ask ONE short question to fill the gap.\n"
        "3. Once you have all four, call the draft_proposal tool.\n"
        "4. Show Zawadi the proposal_text and ask if she wants to edit anything.\n\n"
        "Be warm, concise, and Kenyan in your tone — not corporate."
    ),
    tools=[draft_proposal],
)
