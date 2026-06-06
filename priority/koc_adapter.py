"""
KOC intake adapter.

The adapter converts a nested KOC incident report into a flat priority context.
The core engine works only with this normalized context and does not depend on
the original intake structure.
"""


def normalize_status(value):
    """Normalize status values for consistent rule evaluation."""

    if value is None:
        return None

    return str(value).strip().lower()


def normalize_count(value):
    """Normalize numeric values received from intake sources."""

    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def map_koc_report_to_priority_context(incident_report: dict) -> dict | None:
    """
    Convert a KOC incident report into an engine-friendly context.

    Returns:
        dict: normalized context for fire and technical interventions.
        None: unsupported or excluded incident types, such as standby events.
    """
    incident_type = incident_report.get("incident_type")

    if not incident_type:
        return None

    if incident_type == "fire_protection_standby":
        return None

    fire_details = incident_report.get("fire_details") or {}
    technical_details = incident_report.get("technical_details") or {}
    safety = incident_report.get("safety_assessment") or {}

    large_fire_block = safety.get("large_fire_block") or {}
    technical_disaster_block = safety.get("technical_disaster_block") or {}
    casualty_block = safety.get("casualty_block") or {}
    height_block = safety.get("height_block") or {}
    fire_near_object_block = safety.get("fire_near_object_block") or {}
    hazardous_materials_block = safety.get("hazardous_materials_block") or {}

    if incident_type == "fire":
        category = fire_details.get("category")
        subcategory = fire_details.get("subcategory")

    elif incident_type == "technical":
        category = technical_details.get("category")
        subcategory = None

    else:
        return None

    return {
        "incident_type": incident_type,
        "category": category,
        "subcategory": subcategory,
        "large_fire_status": normalize_status(
            large_fire_block.get("status")
        ),
        "technical_disaster_status": normalize_status(
            technical_disaster_block.get("status")
        ),
        "hazardous_materials_status": normalize_status(
            hazardous_materials_block.get("status")
        ),
        "fatalities_count": normalize_count(
            casualty_block.get("fatalities_count")
        ),
        "injured_count": normalize_count(
            casualty_block.get("injured_count")
        ),
        "life_threat_status": normalize_status(
            casualty_block.get("life_threat_status")
        ),
        "access_level": normalize_status(
            safety.get("access_level")
        ),
        "height_status": normalize_status(
            height_block.get("status")
        ),
        "fire_near_object_status": normalize_status(
            fire_near_object_block.get("status")
        ),
    }