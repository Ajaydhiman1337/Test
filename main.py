from employee_models import Employee, EmploymentType, build_employee_from_dict
from salary_calculator import (
    calculate_salary_summary,
    apply_raise,
    apply_department_bonus,
    rank_by_seniority,
    total_payroll_cost,
)
from report_formatter import format_full_report, format_department_summary


raw_employees = [
    {"name": "Ajay", "salary": 50000, "bonus": 5000, "department": "Engineering", "years_of_service": 6},
    {"name": "Rahul", "salary": 60000, "bonus": 10000, "department": "engineering", "years_of_service": 2},
    {"name": "Priya", "salary": 55000, "department": "Customer Support", "years_of_service": 4},
    {"name": "Meena", "salary": 45000, "bonus": 2000, "department": "customer_support",
     "years_of_service": 1, "employment_type": "part_time"},
]

employees = [build_employee_from_dict(e) for e in raw_employees]

# Give everyone in "Engineering" a small bonus bump.
bumped = apply_department_bonus(employees, "Engineering", 1000)
print(f"Applied bonus to {bumped} engineering employees")

# Give Ajay a 5% raise.
ajay = next(e for e in employees if e.name == "Ajay")
apply_raise(ajay, 5)

summary = calculate_salary_summary(employees)
report = format_full_report(employees, summary)
print(report)

print(format_department_summary(employees, "Engineering"))
print(format_department_summary(employees, "Customer Support"))

print(f"Total payroll cost: {total_payroll_cost(employees):.2f}")

seniority_order = rank_by_seniority(employees)
print("Seniority ranking:", [e.name for e in seniority_order])