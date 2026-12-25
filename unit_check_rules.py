#!/usr/bin/env python3
"""
Deterministic QA/QC Rule Checker for ALC Rocking Wall (Gates 1-3).
Zero LLM dependency: enforces exact numeric inequalities (actual <= allowable).
"""

from dataclasses import dataclass, asdict
from fractions import Fraction
import json
from typing import Optional


# Certified envelopes & minimum thresholds from engineering_qa_checklist.md
WIND_LIMITS_NM2 = {
    "yokokabe_standard": {"pos_max": 2000.0, "neg_max": 1600.0},
    "rockinwall_standard": {"pos_max": 1827.0, "neg_max": 1217.0},
    "high_power_wall": {"pos_max": 6000.0, "neg_max": 6000.0},
}

CLEARANCE_RULES_MM = {
    "yokokabe_standard": {"column_min": 70.0, "stud_min": 25.0},
    "standard_100mm": {"column_min": 30.0, "stud_min": 25.0},
    "hdr_150mm": {"column_min": 45.0, "stud_min": 25.0},
}

DRIFT_MIN_TRACKING = Fraction(1, 150)  # >= 1/150 required
DRIFT_TESTED_MAX = Fraction(1, 100)    # tested up to +/- 1/100


@dataclass
class CheckResult:
    gate: str
    rule: str
    status: str  # "PASS" | "FAIL" | "RFI"
    actual: str
    allowable: str
    detail: str


def _parse_ratio(value: str) -> Fraction:
    """Parse drift ratio strings like '1/150' or '0.0067' into a Fraction."""
    value = value.strip()
    if "/" in value:
        num, den = value.split("/", 1)
        return Fraction(num.strip()) / Fraction(den.strip())
    return Fraction(value)


def check_gate1_wind(
    system: str,
    wind_pos_nm2: float,
    wind_neg_nm2: float,
    deflection_ratio: Optional[str] = None,
    deflection_type: str = "curtain_wall",
) -> list[CheckResult]:
    """Gate 1: Governing Parameters, Wind Envelope & Deflection Limits."""
    results: list[CheckResult] = []
    if system not in WIND_LIMITS_NM2:
        results.append(CheckResult(
            gate="Gate 1",
            rule="Wind Envelope Lookup",
            status="RFI",
            actual=system,
            allowable=", ".join(WIND_LIMITS_NM2.keys()),
            detail=f"Unknown system '{system}'; verify certified wind limits manually.",
        ))
        return results

    limits = WIND_LIMITS_NM2[system]
    neg_mag = abs(wind_neg_nm2)

    results.append(CheckResult(
        gate="Gate 1",
        rule="Positive Wind Pressure",
        status="PASS" if wind_pos_nm2 <= limits["pos_max"] else "FAIL",
        actual=f"+{wind_pos_nm2:,.0f} N/m^2",
        allowable=f"<= +{limits['pos_max']:,.0f} N/m^2",
        detail="" if wind_pos_nm2 <= limits["pos_max"] else "Positive wind exceeds certified limit.",
    ))

    results.append(CheckResult(
        gate="Gate 1",
        rule="Negative Wind Pressure (Suction)",
        status="PASS" if neg_mag <= limits["neg_max"] else "FAIL",
        actual=f"-{neg_mag:,.0f} N/m^2",
        allowable=f"<= -{limits['neg_max']:,.0f} N/m^2",
        detail="" if neg_mag <= limits["neg_max"] else "Negative wind suction exceeds certified limit; consider HDR or span reduction.",
    ))

    if deflection_ratio is not None:
        max_defl = {
            "floor": Fraction(1, 400),
            "roof": Fraction(1, 250),
            "curtain_wall": Fraction(1, 200),
        }.get(deflection_type, Fraction(1, 200))
        actual_defl = _parse_ratio(deflection_ratio)
        results.append(CheckResult(
            gate="Gate 1",
            rule=f"Deflection Limit ({deflection_type})",
            status="PASS" if actual_defl <= max_defl else "FAIL",
            actual=deflection_ratio,
            allowable=f"<= {max_defl}",
            detail="" if actual_defl <= max_defl else "Deflection exceeds code limit.",
        ))

    return results


def check_gate2_drift(
    drift_target: str,
    base_is_isolated: bool,
    expansion_joint_mm: Optional[float] = None,
) -> list[CheckResult]:
    """Gate 2: Seismic Drift Tracking & Expansion Joint Compliance."""
    results: list[CheckResult] = []
    target = _parse_ratio(drift_target)

    # Rocking wall must be capable of tracking at least 1/150
    results.append(CheckResult(
        gate="Gate 2",
        rule="Inter-Story Drift Capacity",
        status="PASS" if target <= DRIFT_TESTED_MAX else "FAIL",
        actual=drift_target,
        allowable=f">= {DRIFT_MIN_TRACKING} (tested up to +/-{DRIFT_TESTED_MAX})",
        detail="" if target <= DRIFT_TESTED_MAX else "Drift demand exceeds tested +/-1/100 rocking capacity.",
    ))

    results.append(CheckResult(
        gate="Gate 2",
        rule="Base Movement Freedom (Rocking Isolation)",
        status="PASS" if base_is_isolated else "FAIL",
        actual="Isolated" if base_is_isolated else "Rigidly locked by mortar",
        allowable="Isolated (no rigid mortar lock)",
        detail="" if base_is_isolated else "Mortar locks rocking motion; add isolation strip at panel base.",
    ))

    if expansion_joint_mm is None:
        results.append(CheckResult(
            gate="Gate 2",
            rule="Expansion Joint Width",
            status="RFI",
            actual="Not specified",
            allowable="10-20 mm",
            detail="Verify expansion joint width with backup material, bond breaker, and sealant.",
        ))
    else:
        ok = 10.0 <= expansion_joint_mm <= 20.0
        results.append(CheckResult(
            gate="Gate 2",
            rule="Expansion Joint Width",
            status="PASS" if ok else "FAIL",
            actual=f"{expansion_joint_mm:.1f} mm",
            allowable="10-20 mm",
            detail="" if ok else "Expansion joint width is outside the standard 10-20 mm range.",
        ))

    return results


def check_gate3_clearances(
    system: str,
    column_clearance_mm: float,
    stud_clearance_mm: Optional[float] = None,
    piece_angle_spacing_mm: Optional[float] = None,
    rebar_cover_mm: Optional[float] = None,
    bearing_length_mm: Optional[float] = None,
    panel_length_mm: Optional[float] = None,
) -> list[CheckResult]:
    """Gate 3: Clearances, Fasteners, Cover & Panel Bearing."""
    results: list[CheckResult] = []
    rules = CLEARANCE_RULES_MM.get(system, CLEARANCE_RULES_MM["standard_100mm"])

    results.append(CheckResult(
        gate="Gate 3",
        rule=f"Column Clearance ({system})",
        status="PASS" if column_clearance_mm >= rules["column_min"] else "FAIL",
        actual=f"{column_clearance_mm:.1f} mm",
        allowable=f">= {rules['column_min']:.1f} mm",
        detail="" if column_clearance_mm >= rules["column_min"] else f"Column clearance below {rules['column_min']:.0f} mm minimum for {system}.",
    ))

    if stud_clearance_mm is not None:
        results.append(CheckResult(
            gate="Gate 3",
            rule="Stud Clearance",
            status="PASS" if stud_clearance_mm >= rules["stud_min"] else "FAIL",
            actual=f"{stud_clearance_mm:.1f} mm",
            allowable=f">= {rules['stud_min']:.1f} mm",
            detail="" if stud_clearance_mm >= rules["stud_min"] else "Stud clearance below 25 mm minimum.",
        ))

    if piece_angle_spacing_mm is not None:
        results.append(CheckResult(
            gate="Gate 3",
            rule="Piece Angle Spacing",
            status="PASS" if piece_angle_spacing_mm <= 900.0 else "FAIL",
            actual=f"@{piece_angle_spacing_mm:.0f} mm",
            allowable="<= @900 mm",
            detail="" if piece_angle_spacing_mm <= 900.0 else "Piece angle spacing exceeds @900 mm max.",
        ))

    if rebar_cover_mm is not None:
        results.append(CheckResult(
            gate="Gate 3",
            rule="Reinforcement Centroid Cover",
            status="PASS" if rebar_cover_mm >= 12.0 else "FAIL",
            actual=f"{rebar_cover_mm:.1f} mm",
            allowable=">= 12.0 mm",
            detail="" if rebar_cover_mm >= 12.0 else "Cover to reinforcement centroid is below 12 mm.",
        ))

    if bearing_length_mm is not None and panel_length_mm is not None:
        min_bearing = max(40.0, panel_length_mm / 75.0)
        results.append(CheckResult(
            gate="Gate 3",
            rule="Panel Bearing Length",
            status="PASS" if bearing_length_mm >= min_bearing else "FAIL",
            actual=f"{bearing_length_mm:.1f} mm",
            allowable=f">= {min_bearing:.1f} mm (max of 40 mm or L/75)",
            detail="" if bearing_length_mm >= min_bearing else "Insufficient bearing length on supporting beam.",
        ))

    return results


def run_all_checks(spec: dict) -> dict:
    """Run Gates 1-3 on a structured specification dictionary."""
    all_results: list[CheckResult] = []
    all_results.extend(check_gate1_wind(
        system=spec["system"],
        wind_pos_nm2=spec["wind_pos_nm2"],
        wind_neg_nm2=spec["wind_neg_nm2"],
        deflection_ratio=spec.get("deflection_ratio"),
        deflection_type=spec.get("deflection_type", "curtain_wall"),
    ))
    all_results.extend(check_gate2_drift(
        drift_target=spec["drift_target"],
        base_is_isolated=spec["base_is_isolated"],
        expansion_joint_mm=spec.get("expansion_joint_mm"),
    ))
    all_results.extend(check_gate3_clearances(
        system=spec["system"],
        column_clearance_mm=spec["column_clearance_mm"],
        stud_clearance_mm=spec.get("stud_clearance_mm"),
        piece_angle_spacing_mm=spec.get("piece_angle_spacing_mm"),
        rebar_cover_mm=spec.get("rebar_cover_mm"),
        bearing_length_mm=spec.get("bearing_length_mm"),
        panel_length_mm=spec.get("panel_length_mm"),
    ))

    failures = [r for r in all_results if r.status == "FAIL"]
    rfis = [r for r in all_results if r.status == "RFI"]
    return {
        "overall_status": "FAIL" if failures else ("RFI" if rfis else "PASS"),
        "fail_count": len(failures),
        "rfi_count": len(rfis),
        "results": [asdict(r) for r in all_results],
    }


if __name__ == "__main__":
    # Exact benchmark test case used in Run A1 / Run A2 / Run B
    benchmark_case = {
        "system": "yokokabe_standard",
        "wind_pos_nm2": 1800,
        "wind_neg_nm2": -1900,
        "drift_target": "1/150",
        "base_is_isolated": False,
        "expansion_joint_mm": None,
        "column_clearance_mm": 50,
    }
    report = run_all_checks(benchmark_case)
    print(json.dumps(report, indent=2))
