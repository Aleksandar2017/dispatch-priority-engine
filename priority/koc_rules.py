"""
KOC-specific priority rules.

This module defines the KOC ruleset used by the generic priority engine.
It contains baseline priority mapping, escalation rules, labels and priority order.
"""

from priority.priority_core import PriorityRule, PriorityRuleset


PRIORITY_LABELS_MK = {
    "P1": "Критичен",
    "P2": "Висок",
    "P3": "Итен",
    "P4": "Низок",
}


KOC_PRIORITY_ORDER = {
    "P1": 1,
    "P2": 2,
    "P3": 3,
    "P4": 4,
}


# Baseline priority is calculated from incident type, category and subcategory.
# A subcategory value of None means that all subtypes in that category share
# the same baseline priority.
BASELINE_LOOKUP = {
    # Fire incidents — urban fires
    ("fire", "urban_fire", "residential_urban"): "P2",
    ("fire", "urban_fire", "commercial_urban"): "P2",
    ("fire", "urban_fire", "industrial_urban"): "P2",
    ("fire", "urban_fire", "other_urban"): "P3",

    # Fire incidents — rural fires
    ("fire", "rural_fire", "residential_rural"): "P2",
    ("fire", "rural_fire", "auxiliary_rural"): "P2",
    ("fire", "rural_fire", "industrial_rural"): "P2",
    ("fire", "rural_fire", "other_rural"): "P3",

    # Fire incidents — category-level baseline
    ("fire", "open_fire", None): "P4",
    ("fire", "vehicle_fire", None): "P2",
    ("fire", "power_infrastructure_fire", None): "P2",

    # Fire incidents — forest fires
    ("fire", "forest_fire", "high_risk_forest_fire"): "P2",
    ("fire", "forest_fire", "low_forest_fire"): "P3",
    ("fire", "forest_fire", "mixed_forest_fire"): "P3",
    ("fire", "forest_fire", "other_forest_fire"): "P3",

    ("fire", "other_fire", None): "P4",

    # Technical interventions
    ("technical", "traffic_accident", None): "P1",
    ("technical", "flood", None): "P3",
    ("technical", "rescue_building", None): "P3",
    ("technical", "elevator_rescue", None): "P3",
    ("technical", "dangerous_object_removal", None): "P3",
    ("technical", "earthquake", None): "P2",
    ("technical", "other_technical", None): "P3",
}


def has_positive_count(value) -> bool:
    """Return True when the value is a positive integer."""
    return isinstance(value, int) and value > 0


def is_yes(value) -> bool:
    """Return True when a risk indicator is explicitly confirmed."""
    return value == "yes"


def is_unknown(value) -> bool:
    """Return True when the risk status is unknown."""
    return value == "unknown"


# Escalation rules can only keep or increase the current priority.
# The core engine prevents downgrades when a rule target is weaker than the
# already calculated priority.
KOC_ESCALATION_RULES = [
    PriorityRule(
        rule_id="koc_p1_fatalities",
        description="Confirmed fatalities => P1",
        target_priority="P1",
        condition=lambda ctx: has_positive_count(ctx.get("fatalities_count")),
        reason="Потврдени се починати лица.",
    ),
    PriorityRule(
        rule_id="koc_p1_injuries",
        description="Confirmed injuries => P1",
        target_priority="P1",
        condition=lambda ctx: has_positive_count(ctx.get("injured_count")),
        reason="Потврдени се повредени лица.",
    ),
    PriorityRule(
        rule_id="koc_p1_life_threat",
        description="Confirmed life threat => P1",
        target_priority="P1",
        condition=lambda ctx: is_yes(ctx.get("life_threat_status")),
        reason="Потврден е директен ризик по живот на граѓани.",
    ),
    PriorityRule(
        rule_id="koc_p1_large_fire",
        description="Large fire => P1",
        target_priority="P1",
        condition=lambda ctx: is_yes(ctx.get("large_fire_status")),
        reason="Пријавен е пожар од поголеми размери.",
    ),
    PriorityRule(
        rule_id="koc_p1_technical_disaster",
        description="Large technical disaster => P1",
        target_priority="P1",
        condition=lambda ctx: is_yes(ctx.get("technical_disaster_status")),
        reason="Пријавена е природна катастрофа или техничка хаварија од поголеми размери.",
    ),
    PriorityRule(
        rule_id="koc_p1_hazardous_materials",
        description="Hazardous materials risk => P1",
        target_priority="P1",
        condition=lambda ctx: is_yes(ctx.get("hazardous_materials_status")),
        reason="Пријавено е присуство или ризик од опасни материи.",
    ),
    PriorityRule(
        rule_id="koc_p3_fire_near_object",
        description="All fires near object => at least P3",
        target_priority="P3",
        condition=lambda ctx: (
            ctx.get("incident_type") == "fire"
            and is_yes(ctx.get("fire_near_object_status"))
        ),
        reason="Пожарот е во непосредна близина на објект и бара итна реакција.",
    ),
    PriorityRule(
        rule_id="koc_p2_dangerous_object_height",
        description="Dangerous object + height => P2",
        target_priority="P2",
        condition=lambda ctx: (
            ctx.get("category") == "dangerous_object_removal"
            and is_yes(ctx.get("height_status"))
        ),
        reason="Потребно е преместување на опасен објект на висина во населено место.",
    ),
    PriorityRule(
        rule_id="koc_p2_elevator_unknown_life_threat",
        description="Elevator rescue + unknown life threat => P2",
        target_priority="P2",
        condition=lambda ctx: (
            ctx.get("category") == "elevator_rescue"
            and is_unknown(ctx.get("life_threat_status"))
        ),
        reason="Заглавени лица во лифт со непознат ризик по живот.",
    ),
    PriorityRule(
        rule_id="koc_p2_rescue_building_unknown_life_threat",
        description="Building rescue + unknown life threat => P2",
        target_priority="P2",
        condition=lambda ctx: (
            ctx.get("category") == "rescue_building"
            and is_unknown(ctx.get("life_threat_status"))
        ),
        reason="Заглавени лица во објект со непознат ризик по живот.",
    ),
]


KOC_RULESET = PriorityRuleset(
    name="KOC Dispatch Ruleset",
    labels=PRIORITY_LABELS_MK,
    priority_order=KOC_PRIORITY_ORDER,
    baseline_lookup=BASELINE_LOOKUP,
    escalation_rules=KOC_ESCALATION_RULES,
    default_priority="P4",
)
