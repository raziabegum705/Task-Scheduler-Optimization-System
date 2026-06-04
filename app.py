"""
Smart Task Scheduler — FastAPI REST API
Run with: uvicorn app:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import json, os

from scheduler import Task, greedy_schedule, edf_schedule, dp_schedule, topological_sort

app = FastAPI(
    title="Smart Task Scheduler API",
    description="Schedule tasks using Greedy, EDF, and Dynamic Programming algorithms.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Pydantic schemas ----------

class TaskIn(BaseModel):
    id: str
    name: str
    duration: int = Field(..., gt=0, description="Duration in minutes")
    deadline: int = Field(..., gt=0, description="Deadline in minutes from time 0")
    priority: int = Field(5, ge=1, le=10)
    dependencies: List[str] = []
    value: int = Field(1, ge=1)

class ScheduleRequest(BaseModel):
    tasks: List[TaskIn]
    algorithm: str = Field("edf", description="greedy | edf | dp")
    time_budget: Optional[int] = Field(None, description="Required for dp algorithm")

class ScheduledTaskOut(BaseModel):
    id: str
    name: str
    duration: int
    deadline: int
    priority: int
    dependencies: List[str]
    value: int
    start_time: int
    end_time: int
    status: str

class ScheduleResponse(BaseModel):
    algorithm: str
    scheduled: List[ScheduledTaskOut]
    total_tasks: int
    on_time: int
    late: int
    total_value: Optional[int] = None

# ---------- Helpers ----------

def _convert(tasks_in: List[TaskIn]) -> List[Task]:
    return [
        Task(
            id=t.id, name=t.name, duration=t.duration,
            deadline=t.deadline, priority=t.priority,
            dependencies=t.dependencies, value=t.value,
        )
        for t in tasks_in
    ]

# ---------- Routes ----------

@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Smart Task Scheduler API is running."}


@app.post("/schedule", response_model=ScheduleResponse, tags=["Scheduling"])
def schedule(req: ScheduleRequest):
    tasks = _convert(req.tasks)
    algo = req.algorithm.lower()
    total_value = None

    try:
        if algo == "greedy":
            result = greedy_schedule(tasks)
        elif algo == "edf":
            result = edf_schedule(tasks)
        elif algo == "dp":
            if req.time_budget is None:
                raise HTTPException(status_code=422, detail="time_budget is required for dp algorithm")
            result, total_value = dp_schedule(tasks, req.time_budget)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown algorithm '{algo}'. Choose greedy | edf | dp")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    scheduled_out = [ScheduledTaskOut(**s.to_dict()) for s in result]
    on_time = sum(1 for s in result if s.status == "scheduled")
    late = sum(1 for s in result if s.status == "late")

    return ScheduleResponse(
        algorithm=algo,
        scheduled=scheduled_out,
        total_tasks=len(result),
        on_time=on_time,
        late=late,
        total_value=total_value,
    )


@app.post("/topo-sort", tags=["Utilities"])
def topo_sort(tasks_in: List[TaskIn]):
    tasks = _convert(tasks_in)
    try:
        ordered = topological_sort(tasks)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"order": [t.id for t in ordered]}


@app.get("/sample-tasks", tags=["Utilities"])
def sample_tasks():
    """Return a sample task list for quick testing."""
    sample_path = os.path.join(os.path.dirname(__file__), "data", "sample_tasks.json")
    if os.path.exists(sample_path):
        with open(sample_path) as f:
            return json.load(f)
    return {"tasks": []}
