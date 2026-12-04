
from sqlalchemy import create_engine, text
from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL)


def create_tables():

    with engine.begin() as connection:

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS employees (
                emp_id INTEGER PRIMARY KEY,
                name VARCHAR(100),
                department VARCHAR(100),
                designation VARCHAR(100),
                email VARCHAR(150)
            )
        """))

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS leaves (
                leave_id INTEGER PRIMARY KEY,
                emp_id INTEGER REFERENCES employees(emp_id),
                leave_type VARCHAR(50),
                total_days INTEGER,
                used_days INTEGER
            )
        """))

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS payslips (
                payslip_id INTEGER PRIMARY KEY,
                emp_id INTEGER REFERENCES employees(emp_id),
                month VARCHAR(20),
                year INTEGER,
                gross_salary FLOAT,
                deductions FLOAT,
                net_salary FLOAT
            )
        """))

        employee_count = connection.execute(
            text("SELECT COUNT(*) FROM employees")
        ).scalar()

        if employee_count == 0:

            connection.execute(text("""
                INSERT INTO employees VALUES
                (1001, 'Ananya', 'Engineering', 'Developer', 'ananya@gmail.com'),
                (1002, 'Rahul', 'HR', 'HR Executive', 'rahul@gmail.com'),
                (1003, 'Priya', 'Finance', 'Analyst', 'priya@gmail.com'),
                (1004, 'Kiran', 'Engineering', 'Data Engineer', 'kiran@gmail.com'),
                (1005, 'Sneha', 'Sales', 'Sales Executive', 'sneha@gmail.com')
            """))

            connection.execute(text("""
                INSERT INTO leaves VALUES
                (1, 1001, 'Casual', 12, 4),
                (2, 1001, 'Sick', 10, 2),
                (3, 1002, 'Casual', 12, 7),
                (4, 1003, 'Casual', 12, 3),
                (5, 1004, 'Casual', 12, 5),
                (6, 1005, 'Casual', 12, 8)
            """))

            connection.execute(text("""
                INSERT INTO payslips VALUES
                (1, 1001, 'November', 2026, 75000, 9000, 66000),
                (2, 1002, 'November', 2026, 52000, 6000, 46000),
                (3, 1003, 'November', 2026, 68000, 8000, 60000),
                (4, 1004, 'November', 2026, 82000, 10000, 72000),
                (5, 1005, 'November', 2026, 48000, 5000, 43000)
            """))

    print("PostgreSQL tables created successfully!")


if __name__ == "__main__":
    create_tables()
