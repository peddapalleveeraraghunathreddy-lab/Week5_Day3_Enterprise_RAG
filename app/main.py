
from app.router import route_question
from app.database import create_tables

questions = [
    # 3 Policy questions
    "What is the annual leave policy?",
    "What is the work from home policy?",
    "Explain the employee code of conduct policy.",

    # 3 Data questions
    "What is the leave balance for employee 1001?",
    "Show the November payslip for employee 1002.",
    "How many employees are in Engineering?",

    # 2 Mixed questions
    "What is the annual leave policy and what is the leave balance for employee 1001?",
    "Explain the work from home policy and show the payslip for employee 1001 in November."
]

def main():

    create_tables()

    print("\n========== ENTERPRISE RAG TESTING ==========\n")

    print("| Question | Route chosen | Correct route | Answer correct |")
    print("|---|---|---|---|")

    for question in questions:

        result = route_question(question)

        print(
            f"| {question} | {result['route']} | "
            f"{'Y' if result['route'] == ('BOTH' if ' and ' in question.lower() else 'SQL' if any(k in question.lower() for k in ['balance', 'payslip', 'how many employees']) else 'RAG') else 'N'} | Check output |"
        )

        print("-" * 70)


if __name__ == "__main__":
    main()
