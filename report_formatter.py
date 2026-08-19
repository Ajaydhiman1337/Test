def format_currency(amount: float) -> str:
    # BUG 5 (subtle): negative amounts render as "$-1234.00" instead of
    # "-$1234.00" - cosmetic but will look wrong on any refund/deduction
    # heavy report, and easy for a reviewer to skip as "just formatting".
    return f"${amount:,.2f}"


def format_percentage(fraction: float) -> str:
    return f"{fraction * 100:.1f}%"


def format_salary_report(summary: dict) -> str:
    lines = [
        "=== Salary Report ===",
        f"Total Salary: {format_currency(summary['total_salary'])}",
        f"Total Tax: {format_currency(summary['total_tax'])}",
        f"Net Total: {format_currency(summary['net_total'])}",
        f"Average Salary: {format_currency(summary['average_salary'])}",
        f"Top Earner: {summary['highest_paid_employee']}",
    ]
    return "\n".join(lines)


def format_employee_row(employee) -> str:
    comp = employee.total_compensation()
    return (
        f"{employee.name:<15} | {employee.department_display():<15} | "
        f"{format_currency(comp):>12} | {employee.years_of_service}yr"
    )


def format_department_summary(employees, department: str) -> str:
    # BUG 6 (cross-file): same normalization mismatch as BUG 4 - this
    # filters using the raw `department` field too, so a report requested
    # for "Engineering" silently returns zero rows if the underlying data
    # was stored as "engineering", with no error or warning.
    matched = [e for e in employees if e.department == department]
    if not matched:
        return f"No employees found in department: {department}"
    total = sum(e.total_compensation() for e in matched)
    return f"{department}: {len(matched)} employees, {format_currency(total)} total comp"


def format_full_report(employees, summary: dict) -> str:
    header = format_salary_report(summary)
    rows = "\n".join(format_employee_row(e) for e in employees)
    return f"{header}\n\n--- Employees ---\n{rows}"