
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from pathlib import Path

PDF_DIR = Path("data/policies")
PDF_DIR.mkdir(parents=True, exist_ok=True)

policies = {
    "leave_policy.pdf": {
        "title": "Annual Leave Policy",
        "content": """
        Employees receive 12 days of casual leave per calendar year.

        Casual leave should be requested through the employee leave
        portal and approved by the reporting manager before leave begins,
        except in emergencies.

        Employees should coordinate planned leave with their team
        to maintain business continuity.

        Sick leave entitlement is 10 days per calendar year.
        """
    },

    "work_from_home_policy.pdf": {
        "title": "Work From Home Policy",
        "content": """
        Eligible employees may request work from home with prior
        approval from their reporting manager.

        Employees working remotely must remain available during
        agreed working hours and attend scheduled meetings.

        Employees must protect company information and use
        approved devices and networks.

        Managers may require employees to work from the office
        based on business requirements.
        """
    },

    "employee_code_of_conduct.pdf": {
        "title": "Employee Code Of Conduct",
        "content": """
        Employees must act professionally and treat colleagues
        and customers respectfully.

        Employees must protect confidential company information.

        Conflicts of interest must be disclosed.

        Harassment, discrimination, fraud and misuse of company
        assets are prohibited.

        Security requirements must be followed by all employees.
        """
    }
}

styles = getSampleStyleSheet()

for filename, policy in policies.items():

    file_path = PDF_DIR / filename

    document = SimpleDocTemplate(str(file_path))

    content = [
        Paragraph(policy["title"], styles["Title"]),
        Spacer(1, 20),
        Paragraph(
            policy["content"].replace("\n", "<br/><br/>"),
            styles["BodyText"]
        )
    ]

    document.build(content)

    print("Created:", filename)

print("\nAll 3 PDF files created successfully!")
