from typing import Dict, Any
from workflow import (
    WorkflowContext,
    WorkflowEngine,
    build_service_error_workflow,
    build_fee_discrepancy_workflow,
    build_missing_counterparty_workflow,
    build_duplicate_transaction_workflow,
    build_default_workflow,
)


class BaseAgent:
    def __init__(self, name: str):
        self.name = name

    def handle(self, record: Dict) -> Dict[str, Any]:
        raise NotImplementedError


class ServiceErrorAgent(BaseAgent):
    def __init__(self):
        super().__init__("ServiceErrorAgent")

    def handle(self, record: Dict) -> Dict[str, Any]:
        ctx = WorkflowContext(record)
        engine = WorkflowEngine(build_service_error_workflow())
        result = engine.run(ctx)
        return {"agent": self.name, **result}


class FeeDiscrepancyAgent(BaseAgent):
    def __init__(self):
        super().__init__("FeeDiscrepancyAgent")

    def handle(self, record: Dict) -> Dict[str, Any]:
        ctx = WorkflowContext(record)
        engine = WorkflowEngine(build_fee_discrepancy_workflow())
        result = engine.run(ctx)
        return {"agent": self.name, **result}


class MissingCounterpartyAgent(BaseAgent):
    def __init__(self):
        super().__init__("MissingCounterpartyAgent")

    def handle(self, record: Dict) -> Dict[str, Any]:
        ctx = WorkflowContext(record)
        engine = WorkflowEngine(build_missing_counterparty_workflow())
        result = engine.run(ctx)
        return {"agent": self.name, **result}


class DuplicateTransactionAgent(BaseAgent):
    def __init__(self):
        super().__init__("DuplicateTransactionAgent")

    def handle(self, record: Dict) -> Dict[str, Any]:
        ctx = WorkflowContext(record)
        engine = WorkflowEngine(build_duplicate_transaction_workflow())
        result = engine.run(ctx)
        return {"agent": self.name, **result}


class DefaultAgent(BaseAgent):
    def __init__(self):
        super().__init__("DefaultAgent")

    def handle(self, record: Dict) -> Dict[str, Any]:
        ctx = WorkflowContext(record)
        engine = WorkflowEngine(build_default_workflow())
        result = engine.run(ctx)
        return {"agent": self.name, **result}