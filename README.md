# Dispatch Priority Engine

A modular Python rule-based priority engine for emergency dispatch intake analysis.

This project demonstrates a reusable backend architecture for:

- baseline priority calculation
- escalation rule processing
- intake normalization
- explainable decision logic
- emergency dispatch prioritization

---

# Features

- Generic rule engine architecture
- Configurable priority ordering
- KOC-specific ruleset implementation
- Escalation-based priority upgrades
- Explainable priority results
- Public package API
- Automated pytest tests
- CLI demonstration scenarios

---

# Project Structure

~~~text
dispatch_priority_engine/
│
├── priority/
│   ├── __init__.py
│   ├── priority_core.py
│   ├── koc_rules.py
│   └── koc_adapter.py
│
├── tests/
│   ├── test_adapter.py
│   ├── test_baseline_priority.py
│   ├── test_escalation_rules.py
│   └── test_public_api.py
│
├── examples/
│   └── demo_priority_cli.py
│
├── docs/
│   ├── TEST_PLAN.md
│   └── TEST_REPORT.md
│
├── README.md
├── pyproject.toml
├── requirements-dev.txt
└── .gitignore
~~~

---

# Architecture Overview

The project is intentionally separated into independent layers.

| Component | Responsibility |
|---|---|
| `priority_core.py` | Generic reusable priority engine |
| `koc_rules.py` | KOC-specific priority rules |
| `koc_adapter.py` | Intake normalization layer |
| `tests/` | Automated validation |
| `examples/` | Manual CLI demonstrations |
| `docs/` | QA documentation and reports |

---

# Example Usage

~~~python
from priority import analyze_koc_priority

incident_report = {
    "incident_type": "fire",
    "fire_details": {
        "category": "open_fire",
        "subcategory": "container_fire",
    },
    "safety_assessment": {
        "fire_near_object_block": {
            "status": "yes"
        }
    },
}

result = analyze_koc_priority(incident_report)

print(result.priority_level)
print(result.priority_label)
print(result.reasons)
~~~

---

# Running Demo

Run the CLI demonstration:

~~~bash
python -m examples.demo_priority_cli
~~~

---

# Running Tests

Execute automated tests:

~~~bash
pytest
~~~

---

# Priority Engine Workflow

The engine performs the following steps:

1. Intake normalization
2. Baseline priority calculation
3. Escalation rule evaluation
4. Priority comparison
5. Final priority selection
6. Explainable result generation

---

# Example Priority Flow

~~~text
Incoming Incident
        │
        ▼
Normalization Layer
        │
        ▼
Baseline Priority
        │
        ▼
Escalation Rules
        │
        ▼
Priority Comparison
        │
        ▼
Final Explainable Result
~~~

---

# Technical Highlights

- Python dataclasses
- Rule-based escalation engine
- Explainable result objects
- Generic ruleset architecture
- Clean separation of concerns
- Defensive fallback behavior
- Modular backend organization
- pytest automated validation

---

# QA and Testing Strategy

The project includes multiple automated validation layers:

- baseline priority tests
- escalation rule tests
- adapter normalization tests
- public API tests
- defensive fallback validation
- explainable result verification

The testing approach focuses on:

- predictable rule behavior
- stable escalation logic
- safe fallback handling
- reusable backend architecture

---

# Project Status

Current version:

~~~text
MVP - Minimum Viable Product
~~~

The project is stable for:

- backend architecture demonstration
- portfolio presentation
- educational purposes
- rule-engine experimentation
- future emergency dispatch integrations

---

# Future Expansion Ideas

Planned future improvements may include:

- configurable JSON/YAML rulesets
- SQLite incident persistence
- REST API integration
- FastAPI service layer
- real-time dispatch simulation
- AI-assisted recommendation layer
- incident analytics dashboard
- rule versioning system

---

# Author

Developed by Aleksandar Brankovikj

- Python Backend
- QA Engineering
- Automation Testing
- Emergency Dispatch Systems

---

# Educational Purpose

This project was developed as part of a long-term learning and engineering journey focused on:

- Python backend development
- QA automation
- scalable architecture
- operational dispatch systems
- intelligent incident processing

---

# License

Educational and portfolio use.
