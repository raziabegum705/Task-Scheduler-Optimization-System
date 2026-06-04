# Smart Task Scheduler

A Python project that visualises and compares **Greedy**, **EDF (Earliest Deadline First)**, and **Dynamic Programming** task-scheduling algorithms, complete with a FastAPI REST API and a beautiful light-themed web interface.

---

## Project Structure

```
smart_scheduler/
├── scheduler.py          # Core algorithms (Greedy, EDF, DP, Topo Sort)
├── app.py                # FastAPI REST API
├── main.py               # CLI entry point
├── requirements.txt      # Python dependencies
├── data/
│   └── sample_tasks.json # Sample task data
├── frontend/
│   └── index.html        # Light-themed web UI (open in browser)
└── tests/
    └── test_sched.py     # 12 unit tests (all passing)
```

---

## Quick Start in VSCode

### 1. Open the project
```bash
# Clone or unzip into a folder, then:
code smart_scheduler
```

### 2. Create a virtual environment (recommended)
Open the **integrated terminal** (`Ctrl+` `` ` ``) and run:
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the tests
```bash
python tests/test_sched.py
```
You should see **12 tests pass**.

### 5. Start the API
```bash
uvicorn app:app --reload --port 8000
```
API docs available at: [http://localhost:8000/docs](http://localhost:8000/docs)

### 6. Open the website
Open `frontend/index.html` directly in Chrome (double-click or right-click → Open With → Chrome).  
If the API is running, the badge will show **"API connected"** and scheduling is handled server-side.  
If the API is offline, the app uses a built-in JavaScript fallback — it works either way.

### 7. Run the CLI
```bash
python main.py --algo edf
python main.py --algo greedy
python main.py --algo dp --budget 200
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check |
| POST | `/schedule` | Schedule tasks with chosen algorithm |
| POST | `/topo-sort` | Return tasks in dependency order |
| GET | `/sample-tasks` | Return sample task list |

### Example Request
```bash
curl -X POST http://localhost:8000/schedule \
  -H "Content-Type: application/json" \
  -d '{
    "algorithm": "edf",
    "tasks": [
      {"id":"T1","name":"Task A","duration":30,"deadline":60,"priority":8,"value":5,"dependencies":[]},
      {"id":"T2","name":"Task B","duration":20,"deadline":40,"priority":9,"value":3,"dependencies":[]}
    ]
  }'
```

---

## Algorithms

| Algorithm | Strategy | Best For |
|-----------|----------|----------|
| **Greedy** | Highest priority first | When task priority is the key metric |
| **EDF** | Earliest deadline first | Minimising late/missed deadlines |
| **DP (0-1 Knapsack)** | Maximise value within a time budget | Optimal selection when time is limited |

---

## Running Tests

```bash
python tests/test_sched.py
```

Tests cover:
- Topological sort (no deps, chain, circular dep detection)
- Greedy (priority ordering, all tasks scheduled, no overlap)
- EDF (deadline ordering, dependency respected, late status)
- DP (value maximisation, budget constraint, empty budget)

---

## Pushing to GitHub

### First time
```bash
git init
git add .
git commit -m "Initial commit: Smart Task Scheduler"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/smart-task-scheduler.git
git push -u origin main
```

### Subsequent pushes
```bash
git add .
git commit -m "Your message here"
git push
```

### Suggested Repository Setup
- **Name:** `smart-task-scheduler`
- **Description:** Python scheduling algorithms visualiser with FastAPI + light-themed web UI
- **Tags:** `python`, `algorithms`, `scheduling`, `fastapi`, `greedy`, `dynamic-programming`
- **Visibility:** Public

---

## License
MIT
