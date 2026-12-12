"""Generate IBM-based 100K+ HR data and SCD2 history for Phase 1."""

from __future__ import annotations
import argparse
import random
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

DEPARTMENTS = [
    "Research & Development", "Sales", "Human Resources",
    "Data Engineering", "Finance", "Operations",
]
ROLES = [
    "Data Engineer", "Software Engineer", "Data Analyst",
    "Business Analyst", "HR Specialist", "Project Manager",
    "Sales Executive", "QA Engineer", "Database Administrator",
    "Operations Analyst",
]
RATINGS = ["Needs Improvement", "Meets Expectations", "Exceeds Expectations"]


def rand_date(rng, start: date, end: date) -> date:
    if start >= end:
        return start
    return start + timedelta(days=rng.randint(0, (end - start).days))


def load_ibm(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(
            f"IBM CSV not found: {path}. Put it in data/raw/ or pass --source."
        )
    df = pd.read_csv(path)
    required = [
        "Age", "Attrition", "BusinessTravel", "DailyRate", "Department",
        "Education", "EducationField", "EmployeeNumber", "Gender",
        "HourlyRate", "JobLevel", "JobRole", "MaritalStatus",
        "MonthlyIncome", "PerformanceRating", "TotalWorkingYears",
        "YearsAtCompany",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"IBM CSV is missing columns: {missing}")
    if df.empty or df["EmployeeNumber"].duplicated().any():
        raise ValueError("IBM CSV is empty or EmployeeNumber is not unique.")
    return df


def raw_ibm(df: pd.DataFrame) -> pd.DataFrame:
    mapping = {
        "Age": "age", "Attrition": "attrition",
        "BusinessTravel": "business_travel", "DailyRate": "daily_rate",
        "Department": "department", "Education": "education",
        "EducationField": "education_field", "EmployeeNumber": "employee_number",
        "Gender": "gender", "HourlyRate": "hourly_rate", "JobLevel": "job_level",
        "JobRole": "job_role", "MaritalStatus": "marital_status",
        "MonthlyIncome": "monthly_income", "PerformanceRating": "performance_rating",
        "TotalWorkingYears": "total_working_years", "YearsAtCompany": "years_at_company",
    }
    out = df[list(mapping)].rename(columns=mapping).copy()
    out.insert(0, "source_file", "WA_Fn-UseC_-HR-Employee-Attrition.csv")
    out.insert(1, "ibm_row_number", np.arange(1, len(out) + 1))
    return out


def make_employee(row, employee_id, synthetic, fake, rng, today):
    age = max(18, min(int(row["Age"]), 65))
    tenure = max(0, min(int(row["YearsAtCompany"]), 40))
    approx_hire = today - timedelta(days=tenure * 365)
    hire = rand_date(
        rng,
        max(date(2000, 1, 1), approx_hire - timedelta(days=180)),
        min(today - timedelta(days=30), approx_hire + timedelta(days=180)),
    )
    dob = date(today.year - age, rng.randint(1, 12), rng.randint(1, 28))
    if synthetic:
        name, email, source = fake.name(), f"employee{employee_id}@example.test", "SYNTHETIC_IBM_DERIVED"
    else:
        # IBM source has no names or email addresses.
        name, email, source = f"IBM Employee {employee_id}", f"ibm.employee{employee_id}@example.test", "IBM_HR"

    department = str(row["Department"])
    if department not in DEPARTMENTS:
        department = "Research & Development"
    attrition = "Yes" if str(row["Attrition"]).lower() == "yes" else "No"
    return {
        "batch_id": 1,
        "source_system": source,
        "is_synthetic": int(synthetic),
        "employee_id": int(employee_id),
        "name": name,
        "email": email,
        "phone": fake.phone_number()[:30],
        "gender": str(row["Gender"]),
        "date_of_birth": dob.isoformat(),
        "hire_date": hire.isoformat(),
        "department_name": department,
        "job_role": str(row["JobRole"]),
        "job_level": max(1, min(int(row["JobLevel"]), 5)),
        # Modeling assumption: IBM MonthlyIncome is converted to annual salary.
        "salary": round(float(row["MonthlyIncome"]) * 12, 2),
        "employment_status": "Terminated" if attrition == "Yes" else "Active",
        "attrition": attrition,
    }


def make_employees(ibm, total, fake, rng, today):
    if total < len(ibm):
        raise ValueError(f"--rows must be >= {len(ibm)} to retain all IBM records.")
    source_rows = [r for _, r in ibm.iterrows()]
    ids = [int(r["EmployeeNumber"]) for r in source_rows]
    records = [
        make_employee(r, eid, False, fake, rng, today)
        for r, eid in zip(source_rows, ids)
    ]
    next_id = max(ids) + 1
    for offset in range(total - len(ibm)):
        records.append(make_employee(
            source_rows[offset % len(source_rows)], next_id + offset,
            True, fake, rng, today
        ))
    result = pd.DataFrame(records)
    if result["employee_id"].duplicated().any() or result["email"].duplicated().any():
        raise ValueError("Employee IDs and emails must be unique.")
    return result


def make_history(baseline, rng, today):
    current = baseline.to_dict("records")
    eligible = [
        i for i, e in enumerate(current)
        if date.fromisoformat(e["hire_date"]) < today - timedelta(days=2)
    ]
    selected = rng.sample(eligible, min(len(current) // 5, len(eligible)))
    events = []
    for i in selected:
        e = current[i]
        effective = rand_date(
            rng, date.fromisoformat(e["hire_date"]) + timedelta(days=1),
            today - timedelta(days=1)
        )
        updates = [
            ("salary", e["salary"], round(float(e["salary"]) * rng.uniform(1.04, 1.20), 2), "Annual salary revision"),
            ("department_name", e["department_name"], rng.choice([d for d in DEPARTMENTS if d != e["department_name"]]), "Department transfer"),
            ("job_role", e["job_role"], rng.choice([r for r in ROLES if r != e["job_role"]]), "Role change"),
        ]
        # A promotion is represented by an increase in job_level. Employees
        # already at level 5 cannot be promoted further in this model.
        if int(e["job_level"]) < 5:
            updates.append(("job_level", e["job_level"], int(e["job_level"]) + 1, "Promotion"))
        for attr, old, new, reason in updates:
            events.append({
                "employee_id": e["employee_id"],
                "changed_attribute": attr,
                "old_value": str(old),
                "new_value": str(new),
                "effective_date": effective.isoformat(),
                "change_reason": reason,
                "is_synthetic": e["is_synthetic"],
            })
            e[attr] = new
    history = pd.DataFrame(events, columns=[
        "employee_id", "changed_attribute", "old_value", "new_value",
        "effective_date", "change_reason", "is_synthetic"
    ])
    if not history.empty and history.duplicated(
        ["employee_id", "changed_attribute", "effective_date"]
    ).any():
        raise ValueError("Duplicate employee/attribute/effective-date history.")
    return pd.DataFrame(current), history


def make_departments():
    managers = ["Aarav Sharma", "Ananya Verma", "Rohan Gupta", "Meera Singh", "Kabir Joshi", "Ishita Rao"]
    return pd.DataFrame([
        {"department_id": i, "department_name": d, "manager": managers[i - 1]}
        for i, d in enumerate(DEPARTMENTS, 1)
    ])


def make_projects(count, fake, rng, today):
    rows = []
    for pid in range(1, count + 1):
        start = rand_date(rng, date(2021, 1, 1), today)
        active = rng.random() < 0.30
        end = None if active else rand_date(rng, start, today)
        rows.append({
            "project_id": pid,
            "project_name": f"Project {pid:04d}",
            "project_description": fake.sentence(nb_words=12),
            "project_status": "Active" if active else "Completed",
            "department_name": rng.choice(DEPARTMENTS),
            "start_date": start.isoformat(),
            "end_date": end.isoformat() if end else None,
        })
    return pd.DataFrame(rows)


def make_assignments(employees, projects, rng, today):
    project_rows = projects.to_dict("records")
    rows = []
    for e in employees.to_dict("records"):
        hire = date.fromisoformat(e["hire_date"])
        for p in rng.sample(project_rows, min(rng.randint(1, 2), len(project_rows))):
            earliest = max(hire, date.fromisoformat(p["start_date"]))
            project_end = date.fromisoformat(p["end_date"]) if p["end_date"] else today
            latest = min(today, project_end)
            if earliest > latest:
                continue
            assigned = rand_date(rng, earliest, latest)
            active = (
                e["employment_status"] == "Active"
                and p["end_date"] is None
                and rng.random() < 0.25
            )
            end = None if active else rand_date(rng, assigned, latest)
            rows.append({
                "project_id": p["project_id"], "employee_id": e["employee_id"],
                "assigned_date": assigned.isoformat(),
                "end_date": end.isoformat() if end else None,
                "allocation_percentage": int(rng.choice([25, 50, 75, 100])),
                "role_on_project": e["job_role"],
                "assignment_status": "Active" if active else "Completed",
            })
    frame = pd.DataFrame(rows, columns=[
        "project_id", "employee_id", "assigned_date", "end_date",
        "allocation_percentage", "role_on_project", "assignment_status"
    ])
    if not frame.empty and frame.duplicated(["employee_id", "project_id", "assigned_date"]).any():
        raise ValueError("Duplicate assignment natural key generated.")
    return frame


def make_reviews(employees, assignments, fake, rng, today):
    by_emp = {}
    for a in assignments.to_dict("records"):
        by_emp.setdefault(int(a["employee_id"]), []).append(a)
    rows, rid = [], 1
    for e in employees.to_dict("records"):
        hire = date.fromisoformat(e["hire_date"])
        aa = by_emp.get(int(e["employee_id"]), [])
        for _ in range(2):
            a = rng.choice(aa) if aa else None
            start = max(hire, date.fromisoformat(a["assigned_date"])) if a else hire
            latest = (
                date.fromisoformat(a["end_date"])
                if a and a["end_date"] else today
            )
            project_id = a["project_id"] if a else None
            review_date = rand_date(rng, start, max(start, latest))
            score = round(rng.uniform(1, 5), 2)
            rating = RATINGS[0] if score < 2.5 else (RATINGS[1] if score < 4.2 else RATINGS[2])
            rows.append({
                "review_id": rid, "employee_id": e["employee_id"],
                "project_id": project_id, "review_date": review_date.isoformat(),
                "score": score, "rating": rating,
                "feedback": fake.sentence(nb_words=14), "reviewer_name": fake.name()
            })
            rid += 1
    return pd.DataFrame(rows)


def generate(rows, seed, source, out):
    if rows <= 0:
        raise ValueError("--rows must be positive.")
    today = date.today()
    rng = random.Random(seed)
    fake = Faker("en_IN")
    fake.seed_instance(seed)
    np.random.seed(seed)

    ibm = load_ibm(source)
    raw = raw_ibm(ibm)
    baseline = make_employees(ibm, rows, fake, rng, today)
    current, history = make_history(baseline, rng, today)
    departments = make_departments()
    projects = make_projects(max(20, rows // 500), fake, rng, today)
    assignments = make_assignments(current, projects, rng, today)
    reviews = make_reviews(current, assignments, fake, rng, today)

    emp_ids, project_ids = set(current.employee_id), set(projects.project_id)
    assert set(assignments.employee_id).issubset(emp_ids)
    assert set(assignments.project_id).issubset(project_ids)
    assert set(reviews.employee_id).issubset(emp_ids)
    assert set(reviews.project_id.dropna()).issubset(project_ids)

    out.mkdir(parents=True, exist_ok=True)
    outputs = {
        "stg_raw_ibm_hr.csv": raw,
        "stg_employee_baseline.csv": baseline,
        "stg_employees.csv": current,
        "stg_historical_changes.csv": history,
        "stg_departments.csv": departments,
        "stg_projects.csv": projects,
        "stg_project_assignments.csv": assignments,
        "stg_reviews.csv": reviews,
    }
    for filename, frame in outputs.items():
        frame.to_csv(out / filename, index=False)
        print(f"{filename}: {len(frame):,} rows")
    print(f"\nGenerated {len(current):,} employees; {len(history):,} history rows.")
    print(f"Output folder: {out.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--source", type=Path, default=Path("data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv"))
    parser.add_argument("--out", type=Path, default=Path("data/generated"))
    args = parser.parse_args()
    generate(args.rows, args.seed, args.source, args.out)
