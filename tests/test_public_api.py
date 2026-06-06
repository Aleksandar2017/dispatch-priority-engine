"""
Tests for the package public API.

The public API allows external code to use the package without importing
adapter, ruleset and core engine modules directly.
"""

from priority import analyze_koc_priority
from priority.priority_core import PriorityResult


def test_public_api_returns_priority_result_for_fire():
    """Valid fire reports return a PriorityResult through the public API."""

    report = {
        "incident_type": "fire",
        "fire_details": {
            "category": "open_fire",
            "subcategory": "container_fire",
        },
        "safety_assessment": {},
    }

    result = analyze_koc_priority(report)

    assert isinstance(result, PriorityResult)
    assert result.priority_level == "P4"
    assert result.priority_label == "Низок"


def test_public_api_escalates_fire_near_object():
    """Full public API flow escalates container fire near an object to P3."""

    report = {
        "incident_type": "fire",
        "fire_details": {
            "category": "open_fire",
            "subcategory": "container_fire",
        },
        "safety_assessment": {
            "fire_near_object_block": {
                "status": "yes",
            }
        },
    }

    result = analyze_koc_priority(report)

    assert isinstance(result, PriorityResult)
    assert result.priority_level == "P3"
    assert "koc_p3_fire_near_object" in result.applied_rules


def test_public_api_returns_none_for_fire_protection_standby():
    """Fire-protection standby is intentionally excluded from priority analysis."""

    report = {"incident_type": "fire_protection_standby"}

    result = analyze_koc_priority(report)

    assert result is None


def test_public_api_returns_none_for_unknown_incident_type():
    """Unknown incident types are safely ignored through the public API."""

    report = {"incident_type": "unknown_type"}

    result = analyze_koc_priority(report)

    assert result is None
