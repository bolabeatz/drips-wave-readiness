from dataclasses import dataclass, asdict
from project_prep import utils as U
from typing import List

@dataclass
class Finding:
    id: str
    category: str
    title: str
    status: str
    severity: str  # critical/high/medium/low/info
    message: str
    fix: str = ""
    evidence: str = ""
    profile: str = "generic"

    def to_dict(self):
        data = asdict(self)
        data["evidence"] = U.redact(data.get("evidence", ""))
        return data

@dataclass
class AuditResult:
    project: str
    profile: str
    findings: List[Finding]
    score: float
    recommendation: str

    @property
    def passed(self):
        return sum(1 for f in self.findings if f.status == "pass")

    @property
    def failed(self):
        return sum(1 for f in self.findings if f.status == "fail")

    @property
    def warned(self):
        return sum(1 for f in self.findings if f.status == "warn")
