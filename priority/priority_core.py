"""
Generic priority rule engine.

This module contains the reusable core logic for priority calculation.
It is intentionally domain-agnostic: KOC-specific incident types, categories,
and escalation rules are defined outside this file, in a ruleset module.
"""

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class PriorityResult:
    """Final result returned by the priority engine."""

    priority_level: str
    priority_label: str
    reasons: list[str] = field(default_factory=list)
    applied_rules: list[str] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)


@dataclass
class PriorityRule:
    """One escalation rule evaluated against the priority context."""

    rule_id: str
    description: str
    target_priority: str
    condition: Callable[[dict[str, Any]], bool]
    reason: str


@dataclass
class PriorityRuleset:
    """Configuration object containing labels, baseline rules and escalation rules."""

    name: str
    labels: dict[str, str]
    priority_order: dict[str, int]
    baseline_lookup: dict[tuple[Any, ...], str]
    escalation_rules: list[PriorityRule]
    default_priority: str = "P4"


def get_higher_priority(
    current_priority: str,
    new_priority: str,
    priority_order: dict[str, int],
) -> str:
    """
    Return the stronger priority according to the provided priority order.

    Lower numeric order means higher priority.
    Invalid priority values are handled defensively to avoid runtime crashes.
    """
    if current_priority not in priority_order:
        if new_priority in priority_order:
            return new_priority
        return current_priority

    if new_priority not in priority_order:
        return current_priority

    if priority_order[new_priority] < priority_order[current_priority]:
        return new_priority

    return current_priority


def determine_baseline_priority(
    context: dict[str, Any],
    ruleset: PriorityRuleset,
) -> str:
    """
    Determine the initial priority from the baseline lookup table.

    The engine first tries an exact match:
        (incident_type, category, subcategory)

    If that does not exist, it tries a category-level fallback:
        (incident_type, category, None)
    """
    incident_type = context.get("incident_type")
    category = context.get("category")
    subcategory = context.get("subcategory")

    exact_key = (incident_type, category, subcategory)
    generic_key = (incident_type, category, None)

    if exact_key in ruleset.baseline_lookup:
        return ruleset.baseline_lookup[exact_key]

    if generic_key in ruleset.baseline_lookup:
        return ruleset.baseline_lookup[generic_key]

    return ruleset.default_priority


def analyze_priority(
    context: dict[str, Any],
    ruleset: PriorityRuleset,
) -> PriorityResult:
    """
    Run baseline priority calculation and escalation rule evaluation.

    The engine never downgrades priority. It can only keep the current priority
    or upgrade it when a matching escalation rule requires a stronger level.
    """
    baseline = determine_baseline_priority(context, ruleset)
    final_priority = baseline

    reasons: list[str] = [f"Initial baseline priority: {baseline}."]
    applied_rules: list[str] = ["baseline"]

    for rule in ruleset.escalation_rules:
        try:
            rule_matches = rule.condition(context)
        except Exception:
            rule_matches = False

        if rule_matches:
            upgraded = get_higher_priority(
                final_priority,
                rule.target_priority,
                ruleset.priority_order,
            )

            if upgraded != final_priority:
                final_priority = upgraded
                reasons.append(rule.reason)
                applied_rules.append(rule.rule_id)

    return PriorityResult(
        priority_level=final_priority,
        priority_label=ruleset.labels.get(final_priority, final_priority),
        reasons=reasons,
        applied_rules=applied_rules,
        context=context,
    )