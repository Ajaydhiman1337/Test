from employee_models import Employee, EmploymentType, TaxBracket


TAX_RATES = {
    TaxBracket.LOW: 0.10,
    TaxBracket.MID: 0.22,
    TaxBracket.HIGH: 0.35,
}


def apply_tax(gross: float, bracket: TaxBracket) -> float:
    rate = TAX_RATES.get(bracket, 0.22)
    # BUG 2 (subtle, cross-file-relevant): this returns the AMOUNT of tax
    # to subtract, but callers below sometimes treat this as if it were
    # the NET take-home already — see calculate_salary_summary's
    # "net_total" line, which double-subtracts.
    return gross * rate


def calculate_salary_summary(employees: list[Employee]) -> dict:
    total_salary = 0
    total_tax = 0
    net_total = 0
    highest_paid_employee = None
    highest_compensation = 0

    for employee in employees:
        comp = employee.total_compensation()
        tax = apply_tax(comp, employee.tax_bracket)
        total_salary += employee.salary
        total_tax += tax
        # BUG 2 continued: apply_tax returns the tax amount to subtract,
        # but this line subtracts it AGAIN after already computing net
        # via net_compensation(), which doesn't account for tax at all -
        # so this isn't actually double-subtracting tax, it's subtracting
        # a deduction-adjusted net minus a comp-based tax, silently mixing
        # two different bases. Easy to miss without tracing both call sites.
        net_total += employee.net_compensation() - tax

        if comp > highest_compensation:
            highest_compensation = comp
            highest_paid_employee = employee.name

    average_salary = total_salary / len(employees) if employees else 0

    return {
        "total_salary": total_salary,
        "total_tax": total_tax,
        "net_total": net_total,
        "average_salary": average_salary,
        "highest_paid_employee": highest_paid_employee,
    }


def apply_raise(employee: Employee, percent: float) -> Employee:
    # BUG 3 (local, easy-ish): `percent` is documented/called as a
    # percentage (e.g. 5 for 5%), but this treats it as already a
    # fraction - a caller passing 5 gives a 500% raise instead of 5%.
    employee.salary = employee.salary * (1 + percent)
    return employee


def apply_department_bonus(employees: list[Employee], department: str, bonus_amount: float) -> int:
    count = 0
    for employee in employees:
        # BUG 4 (subtle): department comparison doesn't normalize case or
        # underscores/spaces, so "Engineering" and "engineering" (or
        # "customer_support" vs "Customer Support") silently never match,
        # even though department_display() in employee_models.py implies
        # they should be treated as the same department.
        if employee.department == department:
            employee.bonus += bonus_amount
            count += 1
    return count


def rank_by_seniority(employees: list[Employee]) -> list[Employee]:
    return sorted(employees, key=lambda e: e.years_of_service, reverse=True)


def total_payroll_cost(employees: list[Employee]) -> float:
    return sum(e.total_compensation() for e in employees)