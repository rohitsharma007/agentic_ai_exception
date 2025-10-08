from typing import Dict
import time


def execute_chaser(chaser_code: str, record_id: str) -> Dict:
    """
    Simulate mapping chaser codes to actions. In real world, call APIs, send emails, etc.
    """
    mapping = {
        "C_RETRY_API": lambda: f"Triggered API retry for {record_id}",
        "C_RECALC_FEE": lambda: f"Recalculation triggered for {record_id}",
        "C_ADD_CP": lambda: f"Requested add counterparty for {record_id}",
        "C_MARK_DUP": lambda: f"Marked duplicate for {record_id}",
        "C_MANUAL_REVIEW": lambda: f"Queued {record_id} for manual review",
    }
    action = mapping.get(chaser_code, lambda: f"No action for {chaser_code}")
    # simulate action delay
    time.sleep(0.1)
    result = action()
    return {"chaser_code": chaser_code, "action_result": result}