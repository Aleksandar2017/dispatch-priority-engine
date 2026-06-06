"""
Tests for escalation rules and core priority comparison.

These tests verify that risk indicators can raise the baseline priority while
the engine prevents priority downgrades.
"""

import pytest

from priority.koc_rules import KOC_RULESET
from priority.priority_core import (
    PriorityRule,
    PriorityRuleset,
    analyze_priority,
    get_higher_priority,
)


@pytest.mark.parametrize(
    "context, expected_priority",
    [
        (
            {
                "incident_type": "fire",
                "category": "open_fire",
                "subcategory": "container_fire",
                "injured_count": 1,
            },
            "P1",
        ),
        (
            {
                "incident_type": "fire",
                "category": "open_fire",
                "subcategory": "container_fire",
                "fatalities_count": 1,
            },
            "P1",
        ),
        (
            {
                "incident_type": "fire",
                "category": "open_fire",
                "subcategory": "container_fire",
                "life_threat_status": "yes",
            },
            "P1",
        ),
        (
            {
                "incident_type": "fire",
                "category": "urban_fire",
                "subcategory": "residential_urban",
                "large_fire_status": "yes",
            },
            "P1",
        ),
        (
            {
                "incident_type": "technical",
                "category": "traffic_accident",
                "subcategory": None,
                "technical_disaster_status": "yes",
            },
            "P1",
        ),
        (
            {
                "incident_type": "technical",
                "category": "other_technical",
                "subcategory": None,
                "hazardous_materials_status": "yes",
            },
            "P1",
        ),
    ],
)
def test_p1_escalation_rules(context: dict, expected_priority: str):
    """Critical risk indicators escalate the result to P1."""

    result = analyze_priority(context, KOC_RULESET)

    assert result.priority_level == expected_priority


def test_fire_near_object_escalates_open_fire_to_p3():
    """Open fire near an object escalates from P4 to P3."""

    context = {
        "incident_type": "fire",
        "category": "open_fire",
        "subcategory": "container_fire",
        "fire_near_object_status": "yes",
    }

    result = analyze_priority(context, KOC_RULESET)

    assert result.priority_level == "P3"
    assert "koc_p3_fire_near_object" in result.applied_rules


def test_fire_near_object_does_not_downgrade_vehicle_fire():
    """A P3 rule must not downgrade a fire category that already has P2."""

    context = {
        "incident_type": "fire",
        "category": "vehicle_fire",
        "subcategory": "bus_fire",
        "fire_near_object_status": "yes",
    }

    result = analyze_priority(context, KOC_RULESET)

    assert result.priority_level == "P2"
    assert "koc_p3_fire_near_object" not in result.applied_rules


@pytest.mark.parametrize(
    "category, rule_id",
    [
        ("elevator_rescue", "koc_p2_elevator_unknown_life_threat"),
        ("rescue_building", "koc_p2_rescue_building_unknown_life_threat"),
    ],
)
def test_unknown_life_threat_escalates_selected_technical_cases(
    category: str,
    rule_id: str,
):
    """Selected technical interventions escalate to P2 when life risk is unknown."""

    context = {
        "incident_type": "technical",
        "category": category,
        "subcategory": None,
        "life_threat_status": "unknown",
    }

    result = analyze_priority(context, KOC_RULESET)

    assert result.priority_level == "P2"
    assert rule_id in result.applied_rules


def test_dangerous_object_height_escalates_to_p2():
    """Dangerous object removal at height escalates to P2."""

    context = {
        "incident_type": "technical",
        "category": "dangerous_object_removal",
        "subcategory": None,
        "height_status": "yes",
    }

    result = analyze_priority(context, KOC_RULESET)

    assert result.priority_level == "P2"
    assert "koc_p2_dangerous_object_height" in result.applied_rules


def test_get_higher_priority_does_not_downgrade():
    """Priority comparison keeps the stronger current priority."""

    assert get_higher_priority("P2", "P3", KOC_RULESET.priority_order) == "P2"
    assert get_higher_priority("P1", "P4", KOC_RULESET.priority_order) == "P1"


def test_get_higher_priority_allows_upgrade():
    """Priority comparison allows upgrades to stronger priorities."""

    assert get_higher_priority("P4", "P3", KOC_RULESET.priority_order) == "P3"
    assert get_higher_priority("P3", "P1", KOC_RULESET.priority_order) == "P1"


def test_invalid_target_priority_does_not_crash_engine():
    """Invalid escalation targets are ignored to keep the engine fail-safe."""

    ruleset = PriorityRuleset(
        name="Test Ruleset",
        labels={"P4": "Low"},
        priority_order={"P1": 1, "P2": 2, "P3": 3, "P4": 4},
        baseline_lookup={("demo", "known", None): "P4"},
        escalation_rules=[
            PriorityRule(
                rule_id="invalid_priority_rule",
                description="Invalid priority should not crash the engine",
                target_priority="P9",
                condition=lambda ctx: True,
                reason="Invalid test rule.",
            )
        ],
        default_priority="P4",
    )

    result = analyze_priority(
        context={
            "incident_type": "demo",
            "category": "known",
            "subcategory": None,
        },
        ruleset=ruleset,
    )

    assert result.priority_level == "P4"
    assert "invalid_priority_rule" not in result.applied_rules
