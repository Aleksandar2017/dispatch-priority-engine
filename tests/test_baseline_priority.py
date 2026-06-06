"""
Tests for baseline priority calculation.

Baseline priority is calculated only from incident type, category and
subcategory, before escalation rules are applied.
"""

import pytest

from priority.koc_rules import KOC_RULESET
from priority.priority_core import determine_baseline_priority


@pytest.mark.parametrize(
    "context, expected_priority",
    [
        (
            {
                "incident_type": "fire",
                "category": "open_fire",
                "subcategory": "container_fire",
            },
            "P4",
        ),
        (
            {
                "incident_type": "fire",
                "category": "urban_fire",
                "subcategory": "residential_urban",
            },
            "P2",
        ),
        (
            {
                "incident_type": "fire",
                "category": "rural_fire",
                "subcategory": "other_rural",
            },
            "P3",
        ),
        (
            {
                "incident_type": "technical",
                "category": "traffic_accident",
                "subcategory": None,
            },
            "P1",
        ),
        (
            {
                "incident_type": "technical",
                "category": "elevator_rescue",
                "subcategory": None,
            },
            "P3",
        ),
    ],
)
def test_known_baseline_priorities(context: dict, expected_priority: str):
    """Checks known exact baseline matches from the KOC ruleset."""

    priority = determine_baseline_priority(
        context=context,
        ruleset=KOC_RULESET,
    )

    assert priority == expected_priority


@pytest.mark.parametrize(
    "category, subcategory, expected_priority",
    [
        ("open_fire", "container_fire", "P4"),
        ("vehicle_fire", "bus_fire", "P2"),
        ("power_infrastructure_fire", "transformer_fire", "P2"),
        ("other_fire", "unspecified_fire", "P4"),
    ],
)
def test_generic_baseline_priority_with_none_subcategory(
    category: str,
    subcategory: str,
    expected_priority: str,
):
    """
    Checks category-level baseline fallback.

    The KOC ruleset uses a None subcategory when all subtypes in a category
    share the same baseline priority.
    """

    context = {
        "incident_type": "fire",
        "category": category,
        "subcategory": subcategory,
    }

    priority = determine_baseline_priority(
        context=context,
        ruleset=KOC_RULESET,
    )

    assert priority == expected_priority


def test_unknown_baseline_returns_default_priority():
    """Unknown baseline combinations fall back to the ruleset default."""

    context = {
        "incident_type": "fire",
        "category": "unknown_fire_category",
        "subcategory": "unknown_subcategory",
    }

    priority = determine_baseline_priority(
        context=context,
        ruleset=KOC_RULESET,
    )

    assert priority == "P4"
