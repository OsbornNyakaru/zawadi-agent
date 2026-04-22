"""
Legacy single-file workshop prototype for the Zawadi proposal agent.

The packaged version in ``zawadi_agent/`` is the maintained entrypoint.
"""

from google.adk.agents import Agent


def draft_proposal(
    client_name: str,
    project_type: str,
    budget_kes: int,
    deadline: str,
) -> dict:
    """Draft a simple freelance proposal from a client brief."""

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


root_agent = Agent(
    name="zawadi_proposal_agent",
    model="gemini-2.5-flash",
    description=(
        "A workshop prototype that turns client brief messages into polished "
        "proposal drafts."
    ),
    instruction=(
        "You are Zawadi's business assistant. Extract client name, project type, "
        "budget in KES, and deadline from each brief. If anything is missing, ask "
        "one short follow-up question. Once you have all four, call the "
        "draft_proposal tool and show the result."
    ),
    tools=[draft_proposal],
)
