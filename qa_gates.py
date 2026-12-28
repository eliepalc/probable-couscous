from pathlib import Path
from typing import Dict, List, Tuple


def check_deliverables_gate(output_dir: str | Path = "files") -> Tuple[bool, str]:
    out = Path(output_dir)
    if not out.exists() or not out.is_dir():
        return False, f"DELIVERABLE_GATE_FAIL: Directory '{out}' does not exist."

    valid_files = [
        p for p in out.rglob("*")
        if p.is_file() and p.stat().st_size > 0
    ]
    if not valid_files:
        return (
            False,
            f"DELIVERABLE_GATE_FAIL: '{out}' contains 0 non-empty files. "
            "Write all required deliverable files before finishing.",
        )

    return True, f"DELIVERABLE_GATE_PASS: {len(valid_files)} non-empty file(s) found."


def check_hard_rule_guard(
    rule_results: List[Dict],
    final_message: str,
) -> Tuple[bool, str]:
    flagged = [
        r for r in rule_results
        if r.get("status") in {"FAIL_HARD", "FAIL", "RFI_REQUIRED", "RFI"}
    ]
    if not flagged:
        return True, "RULE_GUARD_PASS: No FAIL_HARD or RFI items pending."

    msg_upper = final_message.upper()
    has_section = (
        "HARD-STOP" in msg_upper
        or "EXCEPTIONS" in msg_upper
        or "RFI" in msg_upper
    )
    missing = [
        f"{r.get('gate', 'Gate?')}: {r.get('check', 'item')} ({r.get('detail', '')})"
        for r in flagged
        if str(r.get("check", "")).upper() not in msg_upper
    ]

    if not has_section or missing:
        lines = "\n".join(f"  - {m}" for m in missing) or "  - Add an explicit Exceptions / RFI section."
        return (
            False,
            "RULE_GUARD_FAIL: Unresolved numeric/RFI items were not escalated in final_message:\n"
            f"{lines}\n"
            "Do NOT mark these as acceptable. Either fix the design in code or log each item "
            "under `### Hard-Stop Exceptions & RFIs`.",
        )

    return True, f"RULE_GUARD_PASS: All {len(flagged)} flagged item(s) explicitly escalated."
