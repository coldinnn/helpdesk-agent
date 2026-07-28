# Helpdesk Triage Agent

AI-powered IT support triage for defense and government contractor environments. Paste a ticket description, get back a severity rating, team routing, escalation decision, and step-by-step resolution guidance — in under 3 seconds.

![Screenshot](https://i.imgur.com/placeholder.png)

## What it does

- Classifies tickets by severity (P1–P4), category, and responsible team
- Flags tickets that need immediate escalation and explains why
- Generates 3–4 concrete resolution steps for the Tier 1 agent
- Estimates resolution time
- Maintains a live triage queue across submissions

Built specifically for environments where ticket misrouting has real consequences — unknown USB devices, air-gapped network failures, CAC card issues, and multi-user outages all get treated differently.

## Stack

- **FastAPI** — REST API with `/api/triage` and `/api/tickets` endpoints
- **Claude claude-opus-4-8** — tool use with a strict JSON schema for structured, consistent output
- **Vanilla JS frontend** — no framework, single HTML file, real-time queue rendering

## Run locally

```bash
git clone https://github.com/coldinnn/helpdesk-agent
cd helpdesk-agent
pip install -r requirements.txt
echo "ANTHROPIC_API_KEY=your_key_here" > .env
python main.py
# → http://localhost:8000
```

## How triage works

Each ticket goes through Claude with a defense-context system prompt and a tool schema that forces structured output:

```python
{
  "severity":   "P1" | "P2" | "P3" | "P4",
  "category":   "Security" | "Network/Connectivity" | "Access/Authentication" | ...,
  "team":       "Tier 1" | "Tier 2" | "Security" | "Infrastructure",
  "summary":    "one-sentence summary",
  "resolution_steps": ["step 1", "step 2", ...],
  "escalate":   true | false,
  "escalation_reason": "why escalation is needed",
  "estimated_resolution_time": "1-2 hours"
}
```

Security tickets (unknown devices, suspicious activity) always route to the Security team regardless of severity. Multi-user outages escalate to Infrastructure. Single-user software issues stay at Tier 1.

## Example triage results

| Ticket | Severity | Team | Escalate |
|--------|----------|------|----------|
| Unknown USB drive found on workstation | P2 | Security | Yes — potential insider threat / exfiltration vector |
| Entire floor lost internet (14 workstations) | P2 | Infrastructure | Yes — beyond Tier 1 scope |
| VPN auth error after Windows update | P3 | Tier 1 | No |
| CAC card not recognized after drop | P3 | Access/Authentication | No |
| Need access to shared drive for audit | P4 | Tier 1 | No |
