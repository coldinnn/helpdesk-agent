import uuid
from datetime import datetime
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from agent import triage

app = FastAPI(title="Helpdesk Triage Agent")

ticket_log: list[dict] = []


class TicketRequest(BaseModel):
    submitter: str
    description: str


@app.get("/", response_class=HTMLResponse)
async def index():
    with open("templates/index.html") as f:
        return f.read()


@app.post("/api/triage")
async def triage_ticket(req: TicketRequest):
    result = triage(req.description)
    ticket = {
        "id": str(uuid.uuid4())[:8].upper(),
        "submitter": req.submitter,
        "description": req.description,
        "created_at": datetime.now().isoformat(),
        **result
    }
    ticket_log.append(ticket)
    return ticket


@app.get("/api/tickets")
async def get_tickets():
    return list(reversed(ticket_log))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
