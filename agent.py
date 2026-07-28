import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

TRIAGE_TOOL = {
    "name": "triage_ticket",
    "description": "Classify and triage an IT support ticket.",
    "input_schema": {
        "type": "object",
        "properties": {
            "severity": {
                "type": "string",
                "enum": ["P1", "P2", "P3", "P4"],
                "description": "P1=system down/mission critical, P2=major impact, P3=moderate, P4=low"
            },
            "category": {
                "type": "string",
                "enum": ["Hardware", "Software", "Access/Authentication", "Network/Connectivity", "Security", "Account Management", "Other"]
            },
            "team": {
                "type": "string",
                "enum": ["Tier 1", "Tier 2", "Security", "Infrastructure"],
                "description": "Tier 1=basic issues, Tier 2=system/network, Security=any security concern, Infrastructure=servers/network infra"
            },
            "summary": {
                "type": "string",
                "description": "One-sentence summary of the issue"
            },
            "resolution_steps": {
                "type": "array",
                "items": {"type": "string"},
                "description": "2-4 concrete steps for the Tier 1 agent to attempt first"
            },
            "escalate": {
                "type": "boolean",
                "description": "Whether this needs immediate escalation beyond Tier 1"
            },
            "escalation_reason": {
                "type": "string",
                "description": "Why escalation is needed, if escalate is true"
            },
            "estimated_resolution_time": {
                "type": "string",
                "description": "Estimated time to resolve, e.g. '15 minutes', '1-2 hours', '1 business day'"
            }
        },
        "required": ["severity", "category", "team", "summary", "resolution_steps", "escalate", "escalation_reason", "estimated_resolution_time"]
    }
}

SYSTEM_PROMPT = """You are an IT helpdesk triage AI for a defense and government contractor environment.
Analyze support tickets and classify them accurately. Be conservative with severity:
- P1 only for total outages or mission-critical system failures
- P2 for significant impact affecting multiple users or blocking critical work
- P3 for single-user issues with a workaround available
- P4 for low-impact requests and general questions

Security-related tickets (unauthorized access, suspicious activity, malware) always go to the Security team regardless of severity.
CAC/PIV card issues go to Access/Authentication category.
Air-gapped or classified network issues escalate to Tier 2 minimum."""


def triage(ticket_text: str) -> dict:
    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        tools=[TRIAGE_TOOL],
        tool_choice={"type": "tool", "name": "triage_ticket"},
        messages=[
            {"role": "user", "content": f"Triage this support ticket:\n\n{ticket_text}"}
        ]
    )

    for block in response.content:
        if block.type == "tool_use" and block.name == "triage_ticket":
            return block.input

    return {"error": "Triage failed"}
