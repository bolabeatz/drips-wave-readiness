from dataclasses import dataclass, asdict
from typing import List, Optional

STATUSES = ("pass", "fail", "warn", "skip")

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
        return asdict(self)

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
