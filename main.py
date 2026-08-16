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
