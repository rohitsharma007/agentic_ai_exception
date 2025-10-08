from typing import Callable, Dict, List, Any, Optional


class WorkflowContext:
    def __init__(self, record: Dict[str, Any]):
        self.record = record
        self.logs: List[Dict[str, Any]] = []
        self.chaser_code: Optional[str] = None
        self.resolution: Optional[str] = None

    def log(self, step: str, result: str, data: Optional[Dict[str, Any]] = None):
        entry: Dict[str, Any] = {"step": step, "result": result}
        if data:
            entry["data"] = data
        self.logs.append(entry)


class WorkflowEngine:
    def __init__(self, steps: List[Callable[["WorkflowContext"], None]]):
        self.steps = steps

    def run(self, ctx: WorkflowContext) -> Dict[str, Any]:
        for step_fn in self.steps:
            step_fn(ctx)
        return {
            "logs": ctx.logs,
            "chaser_code": ctx.chaser_code,
            "resolution": ctx.resolution,
        }


# ---- Step helpers for common exception workflows ----

def step_detect_service_issue(ctx: WorkflowContext):
    desc = (ctx.record.get("description") or "").lower()
    is_timeout = "timeout" in desc or "api" in desc
    ctx.log("detect_service_issue", "identified" if is_timeout else "no_issue", {"timeout": is_timeout})


def step_retry_with_backoff(ctx: WorkflowContext):
    # In real systems, this would call a retrier; here we just log the intent.
    ctx.log("retry_with_backoff", "scheduled", {"policy": "exponential"})
    ctx.chaser_code = ctx.chaser_code or "C_RETRY_API"
    ctx.resolution = ctx.resolution or "Retry API with exponential backoff; check service logs"


def step_fetch_pricing_rules(ctx: WorkflowContext):
    ctx.log("fetch_pricing_rules", "loaded", {"source": "pricing_rules_v1"})


def step_recompute_fee(ctx: WorkflowContext):
    expected = ctx.record.get("expected_amount")
    actual = ctx.record.get("actual_amount")
    mismatch = expected != actual
    ctx.log("recompute_fee", "computed", {"expected": expected, "actual": actual, "mismatch": mismatch})
    ctx.chaser_code = ctx.chaser_code or "C_RECALC_FEE"
    ctx.resolution = ctx.resolution or "Recompute fee using pricing rules; if mismatch email settlement team"


def step_lookup_counterparty(ctx: WorkflowContext):
    cp = ctx.record.get("counterparty") or "UNKNOWN"
    found = cp != "UNKNOWN"
    ctx.log("lookup_counterparty", "searched", {"counterparty": cp, "found": found})
    ctx.chaser_code = ctx.chaser_code or "C_ADD_CP"
    ctx.resolution = ctx.resolution or "Lookup counterparty in master data; if not present escalate to data team"


def step_mark_duplicate(ctx: WorkflowContext):
    ctx.log("mark_duplicate", "flagged")
    ctx.chaser_code = ctx.chaser_code or "C_MARK_DUP"
    ctx.resolution = ctx.resolution or "Mark duplicate and reconcile one occurrence; notify operations"


def step_manual_review(ctx: WorkflowContext):
    ctx.log("manual_review", "queued")
    ctx.chaser_code = ctx.chaser_code or "C_MANUAL_REVIEW"
    ctx.resolution = ctx.resolution or "Manual review required"


# ---- Workflow factories per exception type ----

def build_service_error_workflow() -> List[Callable[[WorkflowContext], None]]:
    return [step_detect_service_issue, step_retry_with_backoff]


def build_fee_discrepancy_workflow() -> List[Callable[[WorkflowContext], None]]:
    return [step_fetch_pricing_rules, step_recompute_fee]


def build_missing_counterparty_workflow() -> List[Callable[[WorkflowContext], None]]:
    return [step_lookup_counterparty]


def build_duplicate_transaction_workflow() -> List[Callable[[WorkflowContext], None]]:
    return [step_mark_duplicate]


def build_default_workflow() -> List[Callable[[WorkflowContext], None]]:
    return [step_manual_review]