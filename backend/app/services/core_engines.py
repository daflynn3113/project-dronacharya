from datetime import datetime, timezone
from typing import Dict, Any, List

K12_COUNTRY_FRAMEWORKS: Dict[str, Dict[str, Any]] = {
    "IN": {
        "board_code": "NCERT_NEP2020",
        "academic_year_start_month": 4,
        "grading_scale": "PERCENTAGE",
        "label_fn": lambda lvl: f"Class {lvl}",
        "stage_fn": lambda lvl: (
            "Foundational/Preparatory (NEP 2020)" if lvl <= 5
            else "Middle Stage (NEP 2020)" if lvl <= 8
            else "Secondary Stage (NEP 2020)"
        ),
    },
    "US": {
        "board_code": "US_COMMON_CORE",
        "academic_year_start_month": 9,
        "grading_scale": "GPA_4_0",
        "label_fn": lambda lvl: f"{lvl}th Grade" if lvl >= 4 else f"Grade {lvl}",
        "stage_fn": lambda lvl: (
            "Elementary School" if lvl <= 5
            else "Middle School" if lvl <= 8
            else "High School"
        ),
    },
    "GB": {
        "board_code": "UK_NATIONAL",
        "academic_year_start_month": 9,
        "grading_scale": "UK_9_1",
        "label_fn": lambda lvl: f"Year {lvl + 1}",
        "stage_fn": lambda lvl: (
            "Key Stage 1-2" if lvl <= 5
            else "Key Stage 3" if lvl <= 8
            else "Key Stage 4 (GCSE)" if lvl <= 10
            else "Key Stage 5 (A-Levels)"
        ),
    },
    "AU": {
        "board_code": "AU_ACARA",
        "academic_year_start_month": 1,
        "grading_scale": "LETTER_A_F",
        "label_fn": lambda lvl: f"Year {lvl}",
        "stage_fn": lambda lvl: (
            "Primary School (ACARA)" if lvl <= 6
            else "Secondary School (ACARA)" if lvl <= 10
            else "Senior Secondary (Years 11-12)"
        ),
    },
}


def resolve_k12_grade_profile(country_code: str, universal_grade_level: int) -> Dict[str, Any]:
    if not (1 <= universal_grade_level <= 12):
        raise ValueError("universal_grade_level must be between 1 and 12.")

    code = country_code.upper()
    framework = K12_COUNTRY_FRAMEWORKS.get(code, {
        "board_code": "GLOBAL_OPEN_K12",
        "academic_year_start_month": 9,
        "grading_scale": "PERCENTAGE",
        "label_fn": lambda lvl: f"Grade {lvl}",
        "stage_fn": lambda lvl: "Global Open K-12",
    })

    return {
        "country_code": code,
        "universal_grade_level": universal_grade_level,
        "board_code": framework["board_code"],
        "local_grade_label": framework["label_fn"](universal_grade_level),
        "school_stage_name": framework["stage_fn"](universal_grade_level),
        "academic_year_start_month": framework["academic_year_start_month"],
        "grading_scale": framework["grading_scale"],
        "tuition_fee_usd": 0.00,
    }


def evaluate_scholarship_eligibility(
    current_status: str,
    cumulative_gpa: float,
    min_required_gpa: float = 2.00,
) -> Dict[str, Any]:
    if cumulative_gpa >= min_required_gpa:
        return {
            "status": "ACTIVE",
            "waiver_percentage": 100,
            "reason": f"CGPA {cumulative_gpa:.2f} meets/exceeds {min_required_gpa:.2f} threshold.",
        }

    if current_status == "ACTIVE":
        return {
            "status": "PROBATION",
            "waiver_percentage": 100,
            "reason": f"CGPA {cumulative_gpa:.2f} dropped below {min_required_gpa:.2f}. Grace probation term granted.",
        }

    return {
        "status": "REVOKED",
        "waiver_percentage": 0,
        "reason": f"CGPA {cumulative_gpa:.2f} remained below {min_required_gpa:.2f} after probation term.",
    }


def calculate_scholarship_pool_contribution(net_revenue_usd: float, allocation_pct: float = 0.25) -> float:
    if net_revenue_usd < 0:
        raise ValueError("Net revenue cannot be negative.")
    return round(net_revenue_usd * allocation_pct, 2)


ANOMALY_PENALTIES: Dict[str, float] = {
    "NO_FACE_DETECTED": 10.0,
    "MULTIPLE_FACES": 25.0,
    "TAB_SWITCH": 15.0,
    "GAZE_AWAY_5S": 5.0,
}


def evaluate_proctoring_telemetry(current_score: float, events: List[str]) -> Dict[str, Any]:
    deduction = sum(ANOMALY_PENALTIES.get(evt, 0.0) for evt in events)
    new_score = max(0.0, round(current_score - deduction, 2))
    status = "FLAGGED_REVIEW" if new_score < 70.0 else "IN_PROGRESS"
    return {
        "integrity_score": new_score,
        "status": status,
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
    }
