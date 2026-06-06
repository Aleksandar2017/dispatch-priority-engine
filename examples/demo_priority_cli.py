"""
CLI Demo — Dispatch Priority Engine

This file provides a simple manual demonstration of the priority engine.

Important:
- This is NOT an automated pytest test.
- This is an example/demo file intended for GitHub and portfolio presentation.
- The purpose is to quickly demonstrate how the engine behaves.

Run from project root:
    python -m examples.demo_priority_cli
"""

from priority import analyze_koc_priority


def print_result(title: str, report: dict, expected: str | None) -> None:
    """
    Execute a single demo scenario and print the result.

    Args:
        title:
            Human-readable scenario description.

        report:
            Simulated intake incident report.

        expected:
            Expected priority result.
            None means the engine should skip processing.
    """

    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

    result = analyze_koc_priority(report)

    if result is None:
        print("Result: Priority engine skipped")
        print("Reason: Unsupported event type")
        print(f"Expected: {expected}")
        return

    print(f"Result:   {result.priority_level} - {result.priority_label}")
    print(f"Expected: {expected}")

    print("\nReasons:")
    for reason in result.reasons:
        print(f"- {reason}")

    print("\nApplied Rules:")
    for rule in result.applied_rules:
        print(f"- {rule}")


def main() -> None:
    """
    Main demo entry point.

    Scenarios demonstrate:
    - baseline priority calculation
    - escalation rules
    - no downgrade behavior
    - skipped priority flow
    """

    scenarios = [
        {
            "title": "1. Container fire without additional risk",
            "expected": "P4",
            "report": {
                "incident_type": "fire",
                "fire_details": {
                    "category": "open_fire",
                    "subcategory": "container_fire",
                },
                "safety_assessment": {},
            },
        },
        {
            "title": "2. Container fire near object",
            "expected": "P3",
            "report": {
                "incident_type": "fire",
                "fire_details": {
                    "category": "open_fire",
                    "subcategory": "container_fire",
                },
                "safety_assessment": {
                    "fire_near_object_block": {"status": "yes"}
                },
            },
        },
        {
            "title": "3. Urban residential fire",
            "expected": "P2",
            "report": {
                "incident_type": "fire",
                "fire_details": {
                    "category": "urban_fire",
                    "subcategory": "residential_urban",
                },
                "safety_assessment": {},
            },
        },
        {
            "title": "4. Fire with injured person",
            "expected": "P1",
            "report": {
                "incident_type": "fire",
                "fire_details": {
                    "category": "open_fire",
                    "subcategory": "dry_grass_fire",
                },
                "safety_assessment": {
                    "casualty_block": {"injured_count": 1}
                },
            },
        },
        {
            "title": "5. Hazardous materials risk",
            "expected": "P1",
            "report": {
                "incident_type": "technical",
                "technical_details": {
                    "category": "other_technical",
                },
                "safety_assessment": {
                    "hazardous_materials_block": {"status": "yes"}
                },
            },
        },
        {
            "title": "6. Fire protection standby",
            "expected": None,
            "report": {
                "incident_type": "fire_protection_standby",
            },
        },
    ]

    for scenario in scenarios:
        print_result(
            title=scenario["title"],
            report=scenario["report"],
            expected=scenario["expected"],
        )


if __name__ == "__main__":
    main()