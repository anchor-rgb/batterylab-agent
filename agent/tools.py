from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ToolContext:
    domains: list[str]
    knowledge_notes: list[str]
    experiment_checks: list[str]
    search_keywords: list[str]

    def to_markdown(self) -> str:
        return "\n".join(
            [
                "## Local Tool Context",
                "",
                f"- Detected domains: {', '.join(self.domains) or 'general battery research'}",
                "",
                "### Knowledge notes",
                *[f"- {item}" for item in self.knowledge_notes],
                "",
                "### Experiment checks",
                *[f"- {item}" for item in self.experiment_checks],
                "",
                "### Suggested search keywords",
                *[f"- {item}" for item in self.search_keywords],
            ]
        )


DOMAIN_RULES = {
    "silicon_anode": {
        "keywords": ["silicon", "si", "硅", "硅碳", "负极", "anode", "膨胀"],
        "notes": [
            "Silicon anodes need analysis of volume expansion, particle fracture, SEI regeneration, and electrical contact loss.",
            "Carbon coating, porous host design, elastic binders, and electrolyte additives are common mitigation routes.",
        ],
        "checks": [
            "Track initial coulombic efficiency, capacity retention, electrode swelling, and post-cycle morphology.",
            "Use SEM/TEM, XPS, EIS, and cross-section imaging to connect structure changes with impedance growth.",
        ],
        "search": ["silicon carbon anode volume expansion", "SEI stability silicon anode", "elastic binder silicon anode"],
    },
    "cycle_life_prediction": {
        "keywords": ["寿命", "预测", "cycle life", "rul", "soh", "健康状态", "deep learning", "机器学习"],
        "notes": [
            "Cycle-life prediction should separate early-cycle features, full-curve time-series modeling, and uncertainty estimation.",
            "Generalization across cell batches, temperatures, C-rates, and protocols is usually harder than fitting one dataset.",
        ],
        "checks": [
            "Use train/test splits by cell batch or protocol, not only random rows.",
            "Report MAE/RMSE plus calibration or confidence intervals when the model is used for decision support.",
        ],
        "search": ["battery cycle life prediction early cycles", "SOH estimation deep learning", "battery RUL uncertainty"],
    },
    "solid_state": {
        "keywords": ["固态", "solid state", "硫化物", "氧化物", "锂金属", "界面阻抗"],
        "notes": [
            "Solid-state batteries are often limited by interfacial contact, dendrite suppression, and electrolyte stability windows.",
            "Pressure, stack design, and interface coatings are part of the electrochemical system, not only packaging details.",
        ],
        "checks": [
            "Measure interfacial impedance before and after cycling under controlled pressure.",
            "Compare symmetric-cell tests with full-cell performance to avoid overclaiming interface stability.",
        ],
        "search": ["solid state battery interface impedance", "sulfide electrolyte lithium metal", "solid electrolyte coating"],
    },
    "thermal_safety": {
        "keywords": ["热安全", "thermal", "runaway", "热失控", "温度", "安全"],
        "notes": [
            "Thermal safety analysis should connect heat generation, gas evolution, separator behavior, and propagation risk.",
            "Cell-level abuse data cannot be directly generalized to module-level safety without thermal coupling analysis.",
        ],
        "checks": [
            "Use ARC/DSC data, temperature gradients, and post-mortem analysis to explain failure triggers.",
            "Distinguish normal operating temperature rise from abuse or runaway thresholds.",
        ],
        "search": ["battery thermal runaway mechanism", "lithium ion battery ARC DSC", "battery safety propagation"],
    },
}


def build_tool_context(topic: str, goal: str, material: str) -> ToolContext:
    text = f"{topic}\n{goal}\n{material}".lower()
    matched = []
    knowledge_notes = []
    experiment_checks = []
    search_keywords = []

    for domain, rule in DOMAIN_RULES.items():
        if any(keyword.lower() in text for keyword in rule["keywords"]):
            matched.append(domain)
            knowledge_notes.extend(rule["notes"])
            experiment_checks.extend(rule["checks"])
            search_keywords.extend(rule["search"])

    if not matched:
        matched = ["general_battery_research"]
        knowledge_notes = [
            "Clarify the battery chemistry, materials, cell format, test protocol, and target performance metric before drawing conclusions.",
            "Separate material-level hypotheses from electrode-level and full-cell-level validation.",
        ]
        experiment_checks = [
            "Define baseline cells, controlled variables, repeat count, and failure criteria before optimization.",
            "Pair electrochemical data with at least one structural or chemical characterization method.",
        ]
        search_keywords = ["battery material mechanism", "electrochemical characterization", "battery failure analysis"]

    return ToolContext(
        domains=matched,
        knowledge_notes=_unique(knowledge_notes),
        experiment_checks=_unique(experiment_checks),
        search_keywords=_unique(search_keywords),
    )


def _unique(items: list[str]) -> list[str]:
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result
