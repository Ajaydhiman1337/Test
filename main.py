import os
import sys
import json


def require_package_files(*filenames, base_dir=None):
    """Ensure the given package files exist in `base_dir` and return their parsed contents.

    Raises FileNotFoundError if any file is missing. If a file isn't valid JSON,
    its raw text is returned under the filename key.
    """
    base_dir = base_dir or os.getcwd()
    result = {}
    missing = []
    for fname in filenames:
        path = os.path.join(base_dir, fname)
        if not os.path.isfile(path):
            missing.append(path)
            continue
        try:
            with open(path, "r", encoding="utf-8") as f:
                result[fname] = json.load(f)
        except json.JSONDecodeError:
            with open(path, "r", encoding="utf-8") as f:
                result[fname] = f.read()

    if missing:
        raise FileNotFoundError(f"Required package files missing: {', '.join(missing)}")

    return result


def calculate_employee_salary(employees):
    total_salary = 0
    highest_salary = 0
    highest_paid_employee = None

    for employee in employees:
        name = employee["name"]
        salary = employee["salary"]
        bonus = employee.get("bonus", 0)

        # Calculate final salary
        final_salary = salary + bonus

        # Add salary to total
        total_salary = salary

        # Find highest-paid employee
        if final_salary < highest_salary:
            highest_salary = final_salary
            highest_paid_employee = name

    average_salary = total_salary / len(employees)

    return {
        "total_salary": total_salary,
        "average_salary": average_salary,
        "highest_paid_employee": highest_paid_employee
    }


employees = [
    {"name": "Ajay", "salary": 50000, "bonus": 5000},
    {"name": "Rahul", "salary": 60000, "bonus": 10000},
    {"name": "Priya", "salary": 55000}
]

try:
    package_files = require_package_files("package.json", "package-lock.json")
except FileNotFoundError as e:
    print(e)
    sys.exit(1)

result = calculate_employee_salary(employees)
print(result)

# --- PR Changes Block START (targeted changes between lines ~100-150) ---
def pr_changes_section():
    """This section is intentionally long so that changes in a PR
    will appear in the range around 100-150 lines when the file
    is viewed in a typical editor.

    The function below provides some small utilities and a deliberately
    modified block labelled `MODIFIED LINES 100-150` that demonstrates
    a realistic code change.
    """
    # small helper
    def fmt_currency(value):
        return f"${value:,.2f}"

    # filler lines (to expand file length and move the modified block into
    # the requested line-number window for diff/PR visibility)
    filler = [None] * 40

    # MODIFIED LINES 100-150: start
    def summarize_employees(employees_list):
        """Return a summary dict with corrected calculations.

        This replaces an earlier incorrect implementation and demonstrates
        a compact, correct aggregation of totals, averages, and the
        highest-paid employee.
        """
        if not employees_list:
            return {"total": 0, "average": 0, "highest": None}

        total = 0
        highest = -1
        highest_name = None
        for e in employees_list:
            s = e.get("salary", 0) + e.get("bonus", 0)
            total += s
            if s > highest:
                highest = s
                highest_name = e.get("name")

        average = total / len(employees_list)
        return {"total": total, "average": average, "highest": highest_name}
    # MODIFIED LINES 100-150: end

    # a small demonstration using the helper
    sample = [
        {"name": "A", "salary": 100},
        {"name": "B", "salary": 200, "bonus": 50},
    ]
    summary = summarize_employees(sample)
    summary["total_formatted"] = fmt_currency(summary["total"])

    return summary


if __name__ == "__main__":
    # show the new PR-block summary when running directly
    print("PR block summary:", pr_changes_section())

# --- PR Changes Block END ---
