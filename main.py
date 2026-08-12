def calculate_employee_salary(employees):
    if not employees:
        return {
            "total_salary": 0,
            "average_salary": 0,
            "highest_paid_employee": None
        }

    total_salary = 0
    highest_salary = float("-inf")
    highest_paid_employee = None

    for employee in employees:
        name = employee["name"]
        salary = employee["salary"]
        bonus = employee.get("bonus", 0)

        final_salary = salary + bonus

        # Add final salary to total
        total_salary += final_salary

        # Find highest-paid employee
        if final_salary > highest_salary:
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

result = calculate_employee_salary(employees)
print(result)
