from typing import Dict, List
import pandas as pd
from classifier import Classifier
from agents import (
    ServiceErrorAgent,
    FeeDiscrepancyAgent,
    MissingCounterpartyAgent,
    DuplicateTransactionAgent,
    DefaultAgent,
)
from chaser import execute_chaser


AGENT_MAP = {
    "ServiceError": ServiceErrorAgent(),
    "FeeDiscrepancy": FeeDiscrepancyAgent(),
    "MissingCounterparty": MissingCounterpartyAgent(),
    "DuplicateTransaction": DuplicateTransactionAgent(),
}


class Orchestrator:
    def __init__(self, mode: str = "SIMULATE"):
        self.classifier = Classifier(mode=mode)

    def load_exceptions(self, path: str) -> List[Dict]:
        df = pd.read_csv(path)
        return df.to_dict(orient="records")

    def process_all(self, records: List[Dict]) -> List[Dict]:
        outputs: List[Dict] = []
        for rec in records:
            meta = self.classifier.classify(rec)
            rec.update(meta)
            exc_type = meta["exception_type"]
            agent = AGENT_MAP.get(exc_type, DefaultAgent())
            agent_out = agent.handle(rec)
            rec.update({
                "resolution": agent_out.get("resolution"),
                "chaser_code": agent_out.get("chaser_code"),
                "workflow_logs": agent_out.get("logs", []),
                "agent": agent_out.get("agent"),
            })
            # execute chaser (simulate)
            chaser_out = execute_chaser(rec.get("chaser_code"), rec.get("exception_id"))
            rec["chaser_result"] = chaser_out
            outputs.append(rec)
        return outputs