from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class EmploymentType(Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"


class TaxBracket(Enum):
    LOW = "low"
    MID = "mid"
    HIGH = "high"


@dataclass
class Employee:
    name: str
    salary: float
    bonus: float = 0.0
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    years_of_service: int = 0
    department: str = "general"
    tax_bracket: Optional[TaxBracket] = None
    deductions: list = field(default_factory=list)

    def total_compensation(self) -> float:
        # BUG 1 (subtle): part-time employees' bonus should be pro-rated
        # by 0.5, but this treats every employment type identically.
        return self.salary + self.bonus

    def add_deduction(self, label: str, amount: float) -> None:
        self.deductions.append({"label": label, "amount": amount})

    def total_deductions(self) -> float:
        return sum(d["amount"] for d in self.deductions)

    def net_compensation(self) -> float:
        return self.total_compensation() - self.total_deductions()

    def years_bonus_multiplier(self) -> float:
        # Loyalty bonus: 1% extra per year of service, capped at 20%.
        return 1 + min(self.years_of_service * 0.01, 0.20)

    def is_senior(self) -> bool:
        return self.years_of_service >= 5

    def department_display(self) -> str:
        return self.department.replace("_", " ").title()


def classify_tax_bracket(annual_income: float) -> TaxBracket:
    if annual_income < 40000:
        return TaxBracket.LOW
    elif annual_income < 120000:
        return TaxBracket.MID
    else:
        return TaxBracket.HIGH


def build_employee_from_dict(data: dict) -> Employee:
    emp = Employee(
        name=data["name"],
        salary=data["salary"],
        bonus=data.get("bonus", 0),
        employment_type=EmploymentType(data.get("employment_type", "full_time")),
        years_of_service=data.get("years_of_service", 0),
        department=data.get("department", "general"),
    )
    emp.tax_bracket = classify_tax_bracket(emp.total_compensation())
    return emp