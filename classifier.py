from typing import Dict
import re


class Classifier:
    """
    Simulated classifier. Replace classify(...) with real LLM call if needed.
    """

    def __init__(self, mode: str = "SIMULATE", llm_client=None):
        self.mode = mode
        self.llm = llm_client

    def classify(self, record: Dict) -> Dict:
        desc = (record.get("description") or "").lower()

        # simple rule-based classification
        if "timeout" in desc or "api" in desc:
            exc_type = "ServiceError"
        elif (
            "fee" in desc
            or "amount" in desc
            or re.search(r"\b\d+\b", desc)
            and "expected" in desc
        ):
            exc_type = "FeeDiscrepancy"
        elif "missing" in desc or "missing counterparty" in desc:
            exc_type = "MissingCounterparty"
        elif "duplicate" in desc:
            exc_type = "DuplicateTransaction"
        elif "not in b" in desc or "not in" in desc:
            exc_type = "MissingRecord"
        else:
            exc_type = "Unknown"

        severity = "HIGH" if exc_type in ["ServiceError", "FeeDiscrepancy"] else "MEDIUM"
        return {"exception_type": exc_type, "severity": severity}