# AI Exception POC

This POC demonstrates an agentic AI orchestration for exception management.

For a deep dive into the architecture and flow, read `ARCHITECTURE.md`.

## Structure
- `data/exceptions.csv`: sample input exceptions
- `output/`: generated `resolutions.json`
- `main.py`: entry point
- `orchestrator.py`: coordinates classification and agent handling
- `classifier.py`: simulated/LLM classifier
- `agents.py`: specialized agents per exception type
- `workflow.py`: workflow engine and reusable steps for sub-agent autonomous flows
- `chaser.py`: maps chaser codes to actions
- `utils.py`: helpers for IO

## Setup
```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\\Scripts\\activate  # Windows
pip install -r requirements.txt
```

## Run
```bash
python main.py --mode SIMULATE --input data/exceptions.csv
```

## Output
- Console shows processing logs.
- `output/resolutions.json` contains structured results and chaser action results.
  Each record now includes `workflow_logs` detailing the autonomous steps executed.

## Switch to REAL_LLM
- AI framework: OpenAI Python SDK (`openai` in `requirements.txt`).
- Configure your API key via environment (e.g., `OPENAI_API_KEY`).
- Update `Classifier.classify()` to call your LLM provider when `mode == "REAL_LLM"`, returning JSON with `exception_type` and `severity`.
- Run: `python main.py --mode REAL_LLM --input data/exceptions.csv`

## Workflow-based Master/Sub-Agent Orchestration
- The Orchestrator (master agent) classifies an exception and assigns a sub-agent.
- Each sub-agent runs a non-deterministic workflow built from reusable steps in `workflow.py`.
- Steps log actions (e.g., detect service issue, retry backoff, recompute fee), producing `workflow_logs`.
- The sub-agent returns `resolution` + `chaser_code`; the orchestrator triggers `chaser.py`.

### End-to-end Flow (short)
- Load exceptions → classify (rule/LLM) → assign sub-agent.
- Sub-agent executes workflow steps → produce `resolution` and `chaser_code` + logs.
- Orchestrator triggers chaser; results saved to `output/resolutions.json`.

### Example DPAD-derived Steps (sample)
- ServiceError: `detect_service_issue` → `retry_with_backoff`
- FeeDiscrepancy: `fetch_pricing_rules` → `recompute_fee`
- MissingCounterparty: `lookup_counterparty`
- DuplicateTransaction: `mark_duplicate`
- Default: `manual_review`