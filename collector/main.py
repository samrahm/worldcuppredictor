from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from collector.db import ROOT, connect, insert_events

app = FastAPI(title="UXSense collector")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory=ROOT / "tracker"), name="static")


class Event(BaseModel):
    session_id: str
    participant_id: str = "anon"
    task_id: str = "none"
    screen: str = ""
    event_type: str
    target: str = ""
    x: float = 0
    y: float = 0
    viewport_w: int = 0
    viewport_h: int = 0
    ts: int


class Batch(BaseModel):
    events: List[Event]


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/events")
def receive(batch: Batch):
    con = connect()
    insert_events(con, [e.model_dump() for e in batch.events])
    con.close()
    return {"stored": len(batch.events)}