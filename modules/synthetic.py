"""Creates the synthetic CAREWISE educator-challenge dataset.

All people, IDs and stories are made up. Run on its own to rebuild the sample files:
    python -m modules.synthetic
"""
from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from modules.schema import (
    AGE_GROUPS, CATEGORIES, COLUMNS, EXPERIENCE_BANDS, SDG_FOR_CATEGORY, STATES,
)

START = date(2025, 1, 1)
END = date(2026, 11, 30)

INST_WEIGHTS = {
    "Government School": 26, "Private School": 20, "Aided School": 10, "Junior College": 10,
    "Degree College": 18, "University": 9, "Polytechnic / ITI": 7,
}
SCHOOL_ROLES = {"Primary Teacher": 40, "Secondary Teacher": 35, "Higher Secondary Teacher": 10,
                "Principal / Headmistress": 5, "Lab / Library Staff": 10}
COLLEGE_ROLES = {"Assistant Professor": 40, "Associate Professor": 14, "Professor": 5,
                 "Guest / Contract Lecturer": 24, "Head of Department": 7,
                 "Principal / Headmistress": 3, "Lab / Library Staff": 7}
JR_ROLES = {"Higher Secondary Teacher": 60, "Guest / Contract Lecturer": 25,
            "Principal / Headmistress": 5, "Lab / Library Staff": 10}

CAT_WEIGHTS = {
    "Workload & Non-teaching Duties": 19, "Pay & Benefits": 12, "Safety & Harassment": 8,
    "Career Growth": 11, "Wellbeing & Mental Health": 12, "Work-life & Caregiving": 11,
    "Infrastructure & Facilities": 9, "Discrimination & Bias": 7, "Commute & Travel": 6,
    "Recognition & Voice": 5,
}
STATE_WEIGHTS = {"Maharashtra": 42, "Karnataka": 9, "Gujarat": 8, "Madhya Pradesh": 9,
                 "Telangana": 7, "Delhi": 6, "Uttar Pradesh": 11, "Tamil Nadu": 8}
AREA_BY_DISTRICT_RURALITY = {"Satara": 0.5, "Solapur": 0.45, "Kolhapur": 0.4, "Belagavi": 0.45,
                             "Jabalpur": 0.4, "Varanasi": 0.4, "Warangal": 0.45, "Madurai": 0.35}

# Month weights: exam / admission seasons are busier
MONTH_W = {1: 1.0, 2: 1.1, 3: 1.4, 4: 1.3, 5: 0.6, 6: 1.1, 7: 1.2, 8: 1.0, 9: 1.0,
           10: 1.3, 11: 1.25, 12: 0.9}

ACTIONS = {
    "Workload & Non-teaching Duties": "Duty roster reviewed with HOD",
    "Pay & Benefits": "Accounts office asked to process payment",
    "Safety & Harassment": "Complaint registered and inquiry started",
    "Career Growth": "Request forwarded to management",
    "Wellbeing & Mental Health": "Referred to counsellor / Tele-MANAS",
    "Work-life & Caregiving": "Flexible timing discussed",
    "Infrastructure & Facilities": "Work order raised",
    "Discrimination & Bias": "Matter raised with grievance cell",
    "Commute & Travel": "Transfer / transport request submitted",
    "Recognition & Voice": "Raised in staff meeting",
}
RESOLVED_NOTES = {
    "Workload & Non-teaching Duties": ["Two periods moved to a new hire", "Admin role rotated to another staff member",
                                       "Data-entry assistant assigned"],
    "Pay & Benefits": ["Salary credited with arrears", "Pay revised as per norms", "Maternity benefit restored"],
    "Safety & Harassment": ["ICC inquiry completed, action taken", "CCTV and guard added near lab block",
                            "Written warning issued to the person"],
    "Career Growth": ["FDP nomination approved", "Promotion file cleared", "Study leave sanctioned"],
    "Wellbeing & Mental Health": ["Counselling sessions completed", "Workload reduced for one term",
                                  "Wellness hour started for staff"],
    "Work-life & Caregiving": ["Timings adjusted", "Meetings moved within working hours", "Creche tie-up arranged"],
    "Infrastructure & Facilities": ["Washroom renovated", "Pad vending machine installed", "Equipment purchased"],
    "Discrimination & Bias": ["Duties reassigned fairly", "Sensitisation session held for staff"],
    "Commute & Travel": ["Transfer approved", "Transport arranged for late duty"],
    "Recognition & Voice": ["Credit corrected in report", "Added to academic committee"],
}
UNRESOLVED_NOTES = ["No response from management", "Educator left the institution",
                    "Closed without action", "Educator chose not to continue"]

DESC = [
    "{sub} has been going on for about {n} weeks and is affecting my teaching.",
    "{sub}. I have raised it informally but nothing has changed.",
    "Facing {sub_l} this term. Several women colleagues face the same.",
    "{sub} - need support from the institution.",
    "Since the new session began: {sub_l}. It adds stress at home and at work.",
]


def _pick(d: dict, rng: random.Random):
    keys = list(d)
    return rng.choices(keys, weights=[d[k] for k in keys], k=1)[0]


def _random_date(rng: random.Random) -> date:
    span = (END - START).days
    while True:
        d = START + timedelta(days=rng.randint(0, span))
        # mild growth over time (more educators joined later)
        growth = 0.7 + 0.6 * ((d - START).days / span)
        if rng.random() < MONTH_W[d.month] * growth / 1.8 and d.weekday() != 6:
            return d


def make_educators(n: int, rng: random.Random) -> list[dict]:
    people = []
    for i in range(n):
        inst = _pick(INST_WEIGHTS, rng)
        if "School" in inst:
            role = _pick(SCHOOL_ROLES, rng)
            subj = rng.choice(["Languages", "Mathematics", "Science", "Social Science",
                               "Physical Education", "Arts & Humanities"])
        elif inst == "Junior College":
            role = _pick(JR_ROLES, rng)
            subj = rng.choice(["Languages", "Mathematics", "Science", "Commerce", "Arts & Humanities"])
        else:
            role = _pick(COLLEGE_ROLES, rng)
            subj = rng.choice(["Engineering", "Computer Science", "Commerce", "Science",
                               "Arts & Humanities", "Mathematics", "Languages"])
        if role == "Lab / Library Staff":
            subj = "Not applicable"
        state = _pick(STATE_WEIGHTS, rng)
        district = rng.choice(STATES[state])
        rural = AREA_BY_DISTRICT_RURALITY.get(district, 0.15)
        area = "Rural" if rng.random() < rural else ("Semi-urban" if rng.random() < 0.3 else "Urban")
        senior = role in ("Professor", "Associate Professor", "Head of Department", "Principal / Headmistress")
        exp = rng.choices(EXPERIENCE_BANDS, weights=[1, 2, 4, 6, 4] if senior else [5, 6, 5, 3, 1])[0]
        age_idx = min(3, max(0, EXPERIENCE_BANDS.index(exp) - rng.choice([0, 1]) + (1 if rng.random() < .3 else 0)))
        people.append(dict(
            educator_id=f"EDU-{1001 + i}", institution_type=inst, area=area, state=state,
            district=district, role=role, subject_area=subj, years_experience=exp,
            age_group=AGE_GROUPS[age_idx], base_stress=rng.gauss(5.5, 1.3),
        ))
    return people


def generate(n_rows: int = 1000, n_educators: int = 380, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    people = make_educators(n_educators, rng)
    rows = []
    for _ in range(n_rows):
        p = rng.choice(people)
        cw = dict(CAT_WEIGHTS)
        if p["role"] == "Guest / Contract Lecturer":
            cw["Pay & Benefits"] *= 3
            cw["Career Growth"] *= 1.4
        if p["area"] == "Rural":
            cw["Commute & Travel"] *= 2.2
            cw["Infrastructure & Facilities"] *= 1.8
        if "School" in p["institution_type"]:
            cw["Workload & Non-teaching Duties"] *= 1.5
        if p["age_group"] in ("31-40",):
            cw["Work-life & Caregiving"] *= 1.6
        cat = _pick(cw, rng)
        sub = rng.choice(CATEGORIES[cat])

        sev_w = [3, 5, 3, 1]
        if cat in ("Safety & Harassment",):
            sev_w = [0.5, 2, 4, 3]
        elif cat in ("Pay & Benefits", "Wellbeing & Mental Health"):
            sev_w = [2, 5, 4, 1.5]
        elif cat in ("Recognition & Voice", "Infrastructure & Facilities"):
            sev_w = [4, 5, 2, 0.4]
        severity = rng.choices(["Low", "Medium", "High", "Critical"], weights=sev_w)[0]
        sev_i = ["Low", "Medium", "High", "Critical"].index(severity)

        logged = _random_date(rng)
        age_days = (END - logged).days

        # who it was reported to
        if cat == "Safety & Harassment" and "Sexual" in sub:
            rep_w = {"Internal Committee (ICC / POSH)": 55, "Women's Cell": 15, "Principal / Director": 10,
                     "Not reported yet": 20}
        else:
            rep_w = {"Not reported yet": 24, "Head of Department": 20, "Principal / Director": 18,
                     "Management / Trust": 8, "Grievance Cell": 8, "Education Department / DEO": 7,
                     "Teachers' Union / Association": 6, "Women's Cell": 6,
                     "Internal Committee (ICC / POSH)": 3 if cat == "Safety & Harassment" else 0}
        reported_to = _pick(rep_w, rng)
        anonymous = "Yes" if rng.random() < (0.55 if cat in ("Safety & Harassment", "Discrimination & Bias") else 0.2) else "No"

        # resolution probability
        p_res = {"Not reported yet": 0.12, "Head of Department": 0.55, "Principal / Director": 0.6,
                 "Management / Trust": 0.5, "Grievance Cell": 0.62, "Education Department / DEO": 0.45,
                 "Teachers' Union / Association": 0.58, "Women's Cell": 0.6,
                 "Internal Committee (ICC / POSH)": 0.72}[reported_to]
        if cat in ("Career Growth", "Discrimination & Bias"):
            p_res -= 0.12
        base_days = {"Infrastructure & Facilities": 45, "Pay & Benefits": 40, "Safety & Harassment": 50,
                     "Career Growth": 70, "Commute & Travel": 75}.get(cat, 28)
        days_needed = max(2, int(rng.lognormvariate(0, 0.6) * base_days * (1.15 - 0.1 * sev_i)))

        action, res_date, days, notes, sat = "", "", "", "", ""
        if reported_to == "Not reported yet":
            status = "Open"
            if rng.random() < p_res and days_needed < age_days:
                status = "Resolved"
        elif rng.random() < p_res and days_needed < age_days:
            status = "Resolved"
        elif age_days > 150 and rng.random() < 0.35:
            status = "Closed - Unresolved"
        else:
            status = rng.choices(["Open", "In Progress", "Escalated"],
                                 weights=[3, 5, 1 + 2 * (sev_i >= 2) + (age_days > 90)])[0]
        if status != "Open" or reported_to != "Not reported yet":
            action = ACTIONS[cat] if status != "Open" else ""
        if status == "Resolved":
            days = days_needed
            res_date = (logged + timedelta(days=days)).isoformat()
            notes = rng.choice(RESOLVED_NOTES[cat])
            sat = rng.choices([2, 3, 4, 5], weights=[1, 3, 5, 3] if days < 40 else [3, 5, 3, 1])[0]
        elif status == "Closed - Unresolved":
            days = rng.randint(60, min(age_days, 240))
            res_date = (logged + timedelta(days=days)).isoformat()
            notes = rng.choice(UNRESOLVED_NOTES)
            sat = rng.choice([1, 1, 2])
        if status == "Escalated":
            action = "Escalated to higher authority"

        stress = p["base_stress"] + 0.7 * sev_i + (0.8 if cat == "Wellbeing & Mental Health" else 0) \
            + (0.6 if cat == "Workload & Non-teaching Duties" else 0) + rng.gauss(0, 1)
        stress = int(min(10, max(1, round(stress))))
        hours = rng.gauss(44, 5) + (7 if cat == "Workload & Non-teaching Duties" else 0) \
            + (3 if "School" in p["institution_type"] else 0)
        hours = int(min(72, max(28, round(hours))))

        desc = rng.choice(DESC).format(sub=sub, sub_l=sub.lower(), n=rng.randint(2, 12))
        last_upd = res_date or (logged + timedelta(days=min(age_days, rng.randint(0, 30)))).isoformat()
        rows.append(dict(
            logged_date=logged.isoformat(), educator_id=p["educator_id"],
            institution_type=p["institution_type"], area=p["area"], state=p["state"],
            district=p["district"], role=p["role"], subject_area=p["subject_area"],
            years_experience=p["years_experience"], age_group=p["age_group"], category=cat,
            sub_issue=sub, severity=severity, description=desc, reported_to=reported_to,
            anonymous=anonymous, status=status, action_taken=action, resolution_date=res_date,
            days_to_resolve=days, resolution_notes=notes, satisfaction=sat, stress_level=stress,
            weekly_work_hours=hours, sdg_goal=SDG_FOR_CATEGORY[cat], last_updated=last_upd,
        ))
    df = pd.DataFrame(rows).sort_values("logged_date", kind="stable").reset_index(drop=True)
    df.insert(0, "challenge_id", [f"CW-{i:05d}" for i in range(1, len(df) + 1)])
    return df[COLUMNS]


def write_sample_files(folder: Path) -> pd.DataFrame:
    folder.mkdir(parents=True, exist_ok=True)
    df = generate()
    df.to_csv(folder / "CAREWISE_Educator_Challenges_1000.csv", index=False)
    return df


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "sample_data"
    d = write_sample_files(out)
    print(f"Wrote {len(d)} rows to {out}")
