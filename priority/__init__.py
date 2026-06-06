"""
Public API for the priority package.

External code should import from this package entry point instead of importing
directly from internal modules whenever possible.
"""

from priority.priority_core import analyze_priority
from priority.koc_rules import KOC_RULESET
from priority.koc_adapter import map_koc_report_to_priority_context


def analyze_koc_priority(incident_report: dict):
    """
    Analyze a KOC incident report and return a priority result.

    The function maps the original incident report into a normalized priority
    context and then delegates the calculation to the generic priority engine.
    Unsupported incident types return None.
    """
    context = map_koc_report_to_priority_context(incident_report)

    if context is None:
        return None

    return analyze_priority(context=context, ruleset=KOC_RULESET)


__all__ = [
    "analyze_priority",
    "analyze_koc_priority",
    "KOC_RULESET",
    "map_koc_report_to_priority_context",
]
