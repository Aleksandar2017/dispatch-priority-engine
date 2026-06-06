"""
Tests for the KOC intake adapter.

These tests verify that nested KOC incident reports are converted into the
flat context expected by the priority engine.
"""

from priority.koc_adapter import map_koc_report_to_priority_context


def test_fire_report_maps_to_priority_context():
    """Maps a fire incident report into the normalized priority context."""

    report = {
        "incident_type": "fire",
        "fire_details": {
            "category": "open_fire",
            "subcategory": "container_fire",
        },
        "safety_assessment": {
            "fire_near_object_block": {"status": "yes"},
            "casualty_block": {
                "fatalities_count": 0,
                "injured_count": 1,
                "life_threat_status": "no",
            },
        },
    }

    context = map_koc_report_to_priority_context(report)

    assert context == {
        "incident_type": "fire",
        "category": "open_fire",
        "subcategory": "container_fire",
        "large_fire_status": None,
        "technical_disaster_status": None,
        "hazardous_materials_status": None,
        "fatalities_count": 0,
        "injured_count": 1,
        "life_threat_status": "no",
        "access_level": None,
        "height_status": None,
        "fire_near_object_status": "yes",
    }


def test_technical_report_maps_to_priority_context():
    """Maps a technical intervention report into the normalized context."""

    report = {
        "incident_type": "technical",
        "technical_details": {
            "category": "elevator_rescue",
        },
        "safety_assessment": {
            "casualty_block": {
                "fatalities_count": 0,
                "injured_count": 0,
                "life_threat_status": "unknown",
            },
            "height_block": {"status": "no"},
        },
    }

    context = map_koc_report_to_priority_context(report)

    assert context["incident_type"] == "technical"
    assert context["category"] == "elevator_rescue"
    assert context["subcategory"] is None
    assert context["fatalities_count"] == 0
    assert context["injured_count"] == 0
    assert context["life_threat_status"] == "unknown"
    assert context["height_status"] == "no"


def test_fire_protection_standby_returns_none():
    """Fire-protection standby is not processed by the priority engine."""

    report = {"incident_type": "fire_protection_standby"}

    context = map_koc_report_to_priority_context(report)

    assert context is None


def test_unknown_incident_type_returns_none():
    """Unknown incident types are safely ignored by the adapter."""

    report = {"incident_type": "unknown_type"}

    context = map_koc_report_to_priority_context(report)

    assert context is None


def test_missing_safety_assessment_does_not_crash():
    """The adapter remains stable when optional safety data is missing."""

    report = {
        "incident_type": "fire",
        "fire_details": {
            "category": "open_fire",
            "subcategory": "dry_grass_fire",
        },
    }

    context = map_koc_report_to_priority_context(report)

    assert context is not None
    assert context["incident_type"] == "fire"
    assert context["category"] == "open_fire"
    assert context["subcategory"] == "dry_grass_fire"
    assert context["injured_count"] == 0
    assert context["fire_near_object_status"] is None


def test_hazardous_materials_status_is_mapped_when_present():
    """Maps hazardous-material risk data when it is present in intake."""

    report = {
        "incident_type": "technical",
        "technical_details": {
            "category": "other_technical",
        },
        "safety_assessment": {
            "hazardous_materials_block": {
                "status": "yes",
            },
        },
    }

    context = map_koc_report_to_priority_context(report)

    assert context["hazardous_materials_status"] == "yes"
