from drips_audit.models import Finding
from drips_audit import utils as U

def F(id, category, title, status, severity, message, fix="", evidence="", profile="generic"):
    return Finding(id=id, category=category, title=title, status=status, severity=severity, message=message, fix=fix, evidence=evidence, profile=profile)
