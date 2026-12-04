"""Evaluate independent gates and controlled optimization objectives."""

from dataclasses import asdict, dataclass
from typing import Any

from .diagnostic_artifacts import STAGE_REPORTS
from .evidence import Experiment, GateState, verified_artifact
from .manifest import fingerprint
from .metrics import Number
from .optimization_policy import (
    CAMPAIGN_FULL,
    CAMPAIGN_PHYSICAL,
    FULL,
    OBJECTIVES,
    PHYSICAL,
    Plan,
    candidate_manifest,
)
from .orfs import stage_plan
from .reference import IMAGE, REVISION
from .verification.policy import verdict as acceptance_verdict


@dataclass(frozen=True)
class Outcome:
    execution_completed: bool
    physical_feasibility: str
    full_acceptance: GateState
    gates: dict[str, GateState]
    excluded_physical_gates: tuple[str, ...]
    comparable: bool
    incompatibilities: tuple[str, ...]
    measured: dict[str, Number | None]
    differences: dict[str, dict[str, Number | None]]
    missing_objectives: tuple[str, ...]
    evidence: dict[str, Any]
    verified_stages: tuple[str, ...] = ()


def verdict(gates: dict[str, GateState], required: tuple[str, ...]) -> GateState:
    states = [gates.get(name, "NOT_CHECKED") for name in required]
    value = acceptance_verdict(["UNKNOWN" if state == "NOT_CHECKED" else state for state in states])
    return value if value in {"PASSED", "FAILED"} else "BLOCKED"


def metric(evidence: Experiment, name: str) -> Number | None:
    if name == "runtime_seconds":
        rows = [
            item["value"]
            for key, item in evidence["metrics"].items()
            if key.startswith(("stage_runtime.", "verification_runtime."))
            and item["status"] == "MEASURED"
            and item["value"] is not None
        ]
        return sum(rows) if rows else None
    entry = evidence["metrics"].get(name)
    return entry["value"] if entry and entry["status"] == "MEASURED" else None


def evaluate(
    plan: Plan,
    baseline: Experiment,
    evidence: Experiment,
    changes: dict[str, int] | None = None,
    *,
    attested: bool = False,
    run_bound: bool = False,
    qualification: dict[str, Any] | None = None,
) -> Outcome:
    base = plan.baseline
    gates = {key: gate["state"] for key, gate in evidence["verification_gates"].items()}
    attempts = {item["stage"]: item for item in evidence["attempts"]}
    completed = all(attempts.get(spec.stage, {}).get("state") == "passed" for spec in STAGE_REPORTS)
    if not attempts and evidence["origin"] == "external":
        # A retained reference can prove terminal output while lacking stage checkpoints.
        completed = gates.get("gds_generation") == gates.get("gds_reopen") == "PASSED"
    gates["physical_stages"] = (
        "PASSED"
        if completed and attempts
        else (
            "FAILED"
            if any(item["state"] == "failed" for item in attempts.values())
            else "NOT_CHECKED"
        )
    )
    gates["artifact_integrity"] = (
        "PASSED"
        if evidence["artifacts"]
        and all(item["availability"] == "VERIFIED" for item in evidence["artifacts"].values())
        else "BLOCKED"
    )
    issues = [
        key
        for key in ("design", "platform", "source_revision", "corner")
        if evidence[key] != baseline[key]
    ]
    baseline_tools, run_tools = baseline["toolchain"], evidence["toolchain"]
    if plan.bringup_through is not None:
        # Early checkpoints can lack the later reports that identify tool versions.
        tool_keys = {"image", "orfs_revision", "library"} | (
            baseline_tools.keys() & run_tools.keys()
        )
        tools_match = all(baseline_tools[key] == run_tools[key] for key in tool_keys)
    else:
        tools_match = baseline_tools == run_tools
    if not tools_match:
        issues.append("toolchain")
    if baseline["required_gates"] != evidence["required_gates"]:
        issues.append("verification_profile")
    sdc = evidence["artifacts"].get(f"results/{base.platform}/{base.design}/base/1_synth.sdc")
    if (
        sdc is None
        or sdc["availability"] != "VERIFIED"
        or sdc["sha256"] != base.sdc_sha256
        or metric(evidence, "clock_period_ns") != base.clock
    ):
        issues.append("constraints")
    if changes is not None and (
        evidence["rtl_identity"] != fingerprint([IMAGE, base.config, REVISION])
    ):
        issues.append("rtl_identity")
    verified_stages = []
    if changes is not None:
        manifest = candidate_manifest(plan, changes)
        if (
            asdict(manifest) != evidence["input_manifest"]
            or evidence["origin"] != "controller"
            or evidence["provenance"]["memory_mib"] != plan.budget.maximum_memory
            or evidence["provenance"]["input_error"]
            or not attested
            or not run_bound
        ):
            issues.append("input_identity")
        if (
            plan.bringup_through is not None
            and not issues
            and gates["artifact_integrity"] == "PASSED"
        ):
            artifacts = evidence["artifacts"]
            for stage in stage_plan(manifest):
                attempt = attempts.get(stage.name)
                if (
                    not attempt
                    or attempt["state"] != "passed"
                    or not all(
                        verified_artifact(artifacts, path)
                        and artifacts[path]["sha256"] == (attempt["artifacts"] or {}).get(path)
                        for path in stage.outputs
                    )
                ):
                    break
                verified_stages.append(stage.name)
    elif evidence["run_id"] != base.run_id:
        issues.append("baseline_identity")
    gates["input_identity"] = "BLOCKED" if issues else "PASSED"
    physical_gates: tuple[str, ...] = PHYSICAL
    full_gates = FULL
    if plan.schema_version == 2:
        physical_gates, full_gates = CAMPAIGN_PHYSICAL, CAMPAIGN_FULL
        qualified = qualification or {}
        if qualified.get("run_id") != evidence["run_id"]:
            qualified = {}
        independent = qualified.get("verification_gates", {})
        for key in ("setup", "hold", "timing_coverage"):
            gates[key] = independent.get(key, "BLOCKED")
        gates["extraction"] = qualified.get("extraction_status", "BLOCKED")
        if (
            qualified.get("implementation_status") != "PASSED"
            and gates["physical_stages"] == "PASSED"
        ):
            gates["physical_stages"] = "BLOCKED"
    names = tuple(
        dict.fromkeys((*OBJECTIVES, "hold_worst_slack_ns", "setup_tns_ns", "instance_count"))
    )
    if plan.bringup_through is not None:
        names += tuple(name for name in evidence["metrics"] if name.startswith("stage."))
    measured = {name: metric(evidence, name) for name in names}
    differences: dict[str, dict[str, Number | None]] = {}
    for name, value in measured.items():
        old = metric(baseline, name)
        first, second = baseline["metrics"].get(name), evidence["metrics"].get(name)
        compatible = name == "runtime_seconds" or (
            first is not None
            and second is not None
            and all(
                first[key] == second[key]
                for key in ("unit", "stage", "corner", "method", "reference")
            )
        )
        if not issues and compatible and old is not None and value is not None:
            delta = value - old
            differences[name] = {
                "absolute": delta,
                "percent": 100 * delta / old
                if old > 0
                and name
                not in {
                    "setup_worst_slack_ns",
                    "hold_worst_slack_ns",
                }
                else None,
            }
    absent = tuple(name for name in plan.objectives if name not in differences)
    physical = verdict(gates, physical_gates)
    full = verdict(gates, full_gates)
    if full == "PASSED" and absent:
        full = "BLOCKED"
    selected = {name: evidence["metrics"][name] for name in names if name in evidence["metrics"]}
    return Outcome(
        completed,
        {"PASSED": "FEASIBLE", "FAILED": "INFEASIBLE", "BLOCKED": "UNVERIFIED"}[physical],
        full,
        gates,
        tuple(name for name in full_gates if name not in physical_gates),
        not issues,
        tuple(issues),
        measured,
        differences,
        absent,
        {
            "run_id": evidence["run_id"],
            "qualification_sha256": qualification.get("qualification_sha256")
            if qualification
            else None,
            "metrics": selected,
            "verification": evidence["verification_gates"],
            "artifact_sha256": {
                path: item["sha256"]
                for path, item in evidence["artifacts"].items()
                if item["availability"] == "VERIFIED"
            },
        },
        tuple(verified_stages),
    )


def frontier(results: dict[str, Outcome], objectives: tuple[str, ...], profile: str) -> list[str]:
    if profile not in {"physical", "full"}:
        raise ValueError("Unknown verification profile")
    if not objectives:
        return []
    eligible = {
        name: item
        for name, item in results.items()
        if item.comparable
        and not item.missing_objectives
        and all(item.measured.get(key) is not None for key in objectives)
        and (
            item.physical_feasibility == "FEASIBLE"
            if profile == "physical"
            else item.full_acceptance == "PASSED"
        )
    }

    def dominates(a: Outcome, b: Outcome) -> bool:
        left = []
        right = []
        for name in objectives:
            sign = 1 if OBJECTIVES[name] == "max" else -1
            x, y = a.measured[name], b.measured[name]
            assert x is not None and y is not None
            left.append(sign * x)
            right.append(sign * y)
        return all(x >= y for x, y in zip(left, right, strict=True)) and left != right

    return [
        name
        for name, result in eligible.items()
        if not any(dominates(other, result) for other in eligible.values())
    ]
