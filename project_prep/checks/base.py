from project_prep.models import Finding
from project_prep import utils as U

def F(id, category, title, status, severity, message, fix="", evidence="", profile="generic"):
    return Finding(id=id, category=category, title=title, status=status, severity=severity, message=message, fix=fix, evidence=evidence, profile=profile)
