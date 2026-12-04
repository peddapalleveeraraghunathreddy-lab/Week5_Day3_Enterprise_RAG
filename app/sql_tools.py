
from sqlalchemy import text
from app.database import engine


def get_leave_balance(emp_id: int):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    emp_id,
                    leave_type,
                    total_days,
                    used_days,
                    (total_days - used_days) AS remaining_days
                FROM leaves
                WHERE emp_id = :emp_id
            """),
            {"emp_id": emp_id}
        )

        return [dict(row._mapping) for row in result]


def get_payslip(emp_id: int, month: str):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    emp_id,
                    month,
                    year,
                    gross_salary,
                    deductions,
                    net_salary
                FROM payslips
                WHERE emp_id = :emp_id
                AND LOWER(month) = LOWER(:month)
            """),
            {
                "emp_id": emp_id,
                "month": month
            }
        )

        return [dict(row._mapping) for row in result]


def count_employees(department: str):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    department,
                    COUNT(*) AS employee_count
                FROM employees
                WHERE LOWER(department) = LOWER(:department)
                GROUP BY department
            """),
            {"department": department}
        )

        return [dict(row._mapping) for row in result]


if __name__ == "__main__":

    print("Leave Balance:")
    print(get_leave_balance(1001))

    print("\nPayslip:")
    print(get_payslip(1001, "November"))

    print("\nEmployee Count:")
    print(count_employees("Engineering"))
