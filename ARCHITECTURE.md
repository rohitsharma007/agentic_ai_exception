# Agentic AI in Exception Management – Project Documentation

This document explains the project’s architecture, execution flow, and how the master–sub agent model operates, aligned to the provided blueprint (Assessment → Multi‑Agent Architecture → TLM Exceptions/Affinity).

## Overview
- Goal: Accelerate exception management by using a master agent to orchestrate specialized sub agents that execute autonomous workflows, with human validation at key checkpoints.
- Inputs: DPAD documents (process steps), system data (exceptions), and optionally LLM reasoning.
- Outputs: Structured resolutions with `workflow_logs`, `chaser_code`, and action results for auditability.

## Components
- `main.py`: Entry point; parses args and calls orchestrator.
- `orchestrator.py`: Master agent; classifies, assigns sub agents, triggers chaser actions, saves outputs.
- `classifier.py`: Classifies exceptions (SIMULATE rule‑based or REAL_LLM via API).
- `agents.py`: Sub agents for each exception type (ServiceError, FeeDiscrepancy, MissingCounterparty, DuplicateTransaction, Default).
- `workflow.py`: Workflow engine and reusable step primitives; builds autonomous workflows per exception type.
- `chaser.py`: Maps `chaser_code` to concrete follow‑up actions.
- `utils.py`: I/O helpers (directories, JSON persistence).
- Data: `data/exceptions.csv` (sample inputs) → `output/resolutions.json` (results).

## Data Inputs
- `data/exceptions.csv` fields: `exception_id`, `source`, `description`, `amount`, `counterparty`, etc.
- In production, inputs would come from TLM Exceptions feed; Affinity is used to show proposed matching.

## Execution Flow
1. Read exceptions
   - `orchestrator.load_exceptions(input_path)` loads CSV records as dictionaries.
2. Classify exception
   - `classifier.Classifier.classify(record, mode)` returns `{exception_type, severity}`.
   - SIMULATE: rule‑based keywords; REAL_LLM: call LLM, validate JSON.
3. Assign sub agent (master agent routing)
   - `orchestrator.assign_agent(exception_type)` selects the appropriate agent class.
4. Execute sub‑agent workflow
   - Agent builds a `WorkflowContext(record)` and selects a workflow from `workflow.py` (e.g., `build_service_error_workflow`).
   - `WorkflowEngine.run()` executes ordered step functions, recording `workflow_logs`, setting `resolution`, and `chaser_code`.
5. Trigger chaser action
   - `chaser.execute_chaser(chaser_code, record)` performs follow‑ups (retry API, recompute fee, manual review, etc.).
6. Persist outputs
   - Orchestrator aggregates: `exception_id`, `exception_type`, `agent`, `resolution`, `chaser_code`, `chaser_result`, `workflow_logs` → saves to `output/resolutions.json`.
7. Human in loop (optional)
   - Review `workflow_logs` and `resolution`; override or approve. In future via UI or workflow checkpoints.

## Master Agent
- Responsibility: End‑to‑end orchestration
  - Classifies incoming exceptions (`classifier.py`).
  - Chooses sub agent based on `exception_type`.
  - Invokes agent `handle(record)`; collects outputs.
  - Executes `chaser_code` and persists results.
- Benefits: Central control, consistent logging, and integration points (TLM, Affinity, DB).

## Sub Agents & Workflows
- Each sub agent represents dedicated logic for an internal/external system’s exception type.
- Sub agents are autonomous: they run non‑deterministic workflows composed of reusable primitives:
  - Examples in `workflow.py`:
    - `step_detect_service_issue`: check status/flags → log outcome.
    - `step_retry_with_backoff`: simulate exponential backoff retries; set `chaser_code="TRIGGER_API_RETRY"`.
    - `step_fetch_pricing_rules`: load pricing config.
    - `step_recompute_fee`: recompute fee; set `chaser_code="TRIGGER_FEE_RECALCULATION"`.
    - `step_lookup_counterparty`: enrich counterparty from master data; set `chaser_code="TRIGGER_MANUAL_REVIEW"` if unresolved.
    - `step_mark_duplicate`: mark duplicate and propose reconciliation.
    - `step_manual_review`: route to queue; set `chaser_code="TRIGGER_MANUAL_REVIEW"`.
- Workflow builders map DPAD steps to executable flows:
  - `build_service_error_workflow()`
  - `build_fee_discrepancy_workflow()`
  - `build_missing_counterparty_workflow()`
  - `build_duplicate_transaction_workflow()`
  - `build_default_workflow()`
- Output: `resolution` message, `chaser_code`, and `workflow_logs` for audit.

## Chaser Actions
- Encapsulated in `chaser.py` with codes:
  - `TRIGGER_API_RETRY`: initiate a retry process.
  - `TRIGGER_FEE_RECALCULATION`: recalc using pricing rules.
  - `TRIGGER_MANUAL_REVIEW`: route to analyst.
  - Others can be added as needed.
- Executed after the sub agent completes its workflow.

## Outputs
- `output/resolutions.json`: one entry per exception with traceability.
```json
{
  "exception_id": "E-1234",
  "source": "TLM",
  "description": "Transfer failed due to service error",
  "exception_type": "ServiceError",
  "agent": "ServiceErrorAgent",
  "resolution": "Service issue detected; retries executed with backoff.",
  "chaser_code": "TRIGGER_API_RETRY",
  "chaser_result": "Simulated API retry initiated",
  "workflow_logs": [
    "Detected service issue from description",
    "Retry attempt 1",
    "Retry attempt 2",
    "Backoff strategy completed"
  ]
}
```

## REAL_LLM Mode
- Where LLM plugs in:
  - Classification: Replace rule logic with LLM reasoning; sanitize and validate JSON outputs.
  - Workflow composition: Use LLM + DPAD documents to select steps dynamically per exception.
- Safety: Always constrain outputs to whitelisted `exception_type` and `chaser_code`, validate schema, and guardrails for prompts.

## TLM Integration
- Exceptions feed: Replace `data/exceptions.csv` with a TLM API/DB ingestion component.
- Affinity: After resolution, annotate proposed matches and present in UI for validation.
- Feedback loop: Persist analyst feedback to improve LLM prompts/rules and step selection.

### Direct Integration Points
- Ingestion: Implement `tlm_ingest.py` (planned) to pull exceptions from TLM (API/DB) and convert to the record schema used in `orchestrator.py`.
- Classification: Use TLM exception metadata (source system, codes) to boost classification accuracy; in REAL_LLM mode, include these fields in the prompt.
- Actions: Chaser actions can call TLM endpoints (e.g., retry reconciliation, update match status, escalate to queues). In `chaser.py`, these are simulated but can be replaced with actual TLM clients.
- Affinity: Publish proposed matches and resolutions to Affinity for analyst validation.

### Data Contracts
- Input contract: `{"exception_id", "source", "description", "amount", "counterparty", ...}`; map from TLM fields.
- Output contract: Resolution JSON with `workflow_logs` and `chaser_result`, designed for downstream dashboards and audit.

## Human In Loop
- Key checkpoints:
  - Low confidence classifications.
  - High‑impact actions (e.g., large fee changes).
  - Manual review routing.
- UI: Future `Streamlit` app to preview `workflow_logs`, approve `resolution`, and trigger chasers.

## Extensibility
- Add a new exception type:
  - Update `classifier.py` to recognize it (or LLM instructions).
  - Create a new sub agent in `agents.py`.
  - Implement step primitives and a `build_<type>_workflow()` in `workflow.py`.
  - Map new `chaser_code` in `chaser.py`.
- Add new systems: Create dedicated sub agents per system to reflect “agents for each internal and external system used.”

## AI Framework and Agents
- AI Framework: Uses the OpenAI Python SDK (`openai` in `requirements.txt`) for REAL_LLM mode. SIMULATE mode relies on rule-based classification.
- Agents:
  - Master Agent: Orchestrator (in `orchestrator.py`).
  - Sub Agents: `ServiceErrorAgent`, `FeeDiscrepancyAgent`, `MissingCounterpartyAgent`, `DuplicateTransactionAgent`, `DefaultAgent` (in `agents.py`).
- Workflow Engine: Custom lightweight engine in `workflow.py` that executes step functions over a `WorkflowContext`.

## Multi‑Agent Reasoning with TLM
- Reasoning to classify:
  - Combine DPAD process steps with TLM exception metadata (codes, descriptions) to infer `exception_type`.
  - REAL_LLM mode: prompt structure includes TLM fields and DPAD guidance; outputs validated JSON.
- Reasoning to resolve:
  - Sub agents translate classification into workflows, which are step lists that encode resolution logic (retry, recompute, enrich, mark as duplicate, manual review).
  - Each step can read/write context; logs capture decisions for audit and human‑in‑loop checkpoints.
- Integration path:
  - Replace CSV with TLM ingestion → same orchestrator flow.
  - Extend `chaser.py` to call TLM APIs for actual actions (e.g., change reconciliation status, create tickets).
  - Persist results to a DB and optionally push to Affinity for visual matching.

## Execution Commands
- Setup virtualenv and install dependencies:
  - `python -m venv venv`
  - `source venv/bin/activate` (macOS/Linux)
  - `pip install -r requirements.txt`
- Run in SIMULATE mode with CSV input:
  - `python main.py --mode SIMULATE --input data/exceptions.csv`
- Run in REAL_LLM mode (after configuring API keys in environment):
  - `python main.py --mode REAL_LLM --input data/exceptions.csv`
- Outputs are written to `output/resolutions.json` with `workflow_logs`.

## Operational Notes
- Persistence: Results saved via `utils.save_json()`; add DB integration for production analytics.
- Observability: `workflow_logs` provide stepwise traceability.
- Configuration: Externalize thresholds, pricing rules, and backoff parameters for environment‑specific control.

## Quick Start
- See `README.md` for setup and run instructions.