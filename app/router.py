
import re
import chromadb
import time

from app.config import CHROMA_DIR, COLLECTION_NAME
from app.sql_tools import (
    get_leave_balance,
    get_payslip,
    count_employees
)

# Connect to ChromaDB
client = chromadb.PersistentClient(path=CHROMA_DIR)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


def extract_emp_id(question):

    match = re.search(r"\b\d{4}\b", question)

    if match:
        return int(match.group())

    return None


def retrieve_policy(question):

    if collection.count() == 0:
        return "No policy documents found. Please run ingestion first.", []

    results = collection.query(
        query_texts=[question],
        n_results=min(3, collection.count())
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    answer = "\n".join(documents)

    sources = list(set(
        metadata["source"] for metadata in metadatas
    ))

    return answer, sources


def execute_sql(question):

    q = question.lower()

    emp_id = extract_emp_id(question)

    if "payslip" in q or "salary" in q:

        if not emp_id:
            return "Please provide employee ID."

        month_match = re.search(
            r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\b",
            question,
            re.IGNORECASE
        )

        month = month_match.group() if month_match else "November"

        return get_payslip(emp_id, month)

    elif "leave" in q:

        if not emp_id:
            return "Please provide employee ID."

        return get_leave_balance(emp_id)

    elif "employee" in q or "department" in q:

        departments = [
            "Engineering",
            "HR",
            "Finance",
            "Sales"
        ]

        for department in departments:

            if department.lower() in q:
                return count_employees(department)

        return "Please specify a department."

    return "No matching SQL function found."


def route_question(question):

    start_time = time.perf_counter()

    q = question.lower()

    policy_keywords = [
        "policy",
        "guideline",
        "work from home",
        "code of conduct",
        "annual leave policy",
        "leave entitlement",
        "leave procedure"
    ]

    sql_keywords = [
        "leave balance",
        "payslip",
        "salary",
        "employee count",
        "how many employees",
        "employees in",
        "department"
    ]

    is_policy = any(word in q for word in policy_keywords)
    is_sql = (
        any(word in q for word in sql_keywords)
        or bool(extract_emp_id(question))
    )

    if is_policy and is_sql:
        route = "BOTH"

    elif is_sql:
        route = "SQL"

    else:
        route = "RAG"

    answer = []
    sources = []

    if route in ["RAG", "BOTH"]:

        policy_answer, policy_sources = retrieve_policy(question)

        answer.append(
            "POLICY ANSWER:\n" + policy_answer
        )

        sources.extend(policy_sources)

    if route in ["SQL", "BOTH"]:

        sql_answer = execute_sql(question)

        answer.append(
            "DATABASE ANSWER:\n" + str(sql_answer)
        )

        sources.append("PostgreSQL")

    elapsed_time = round(
        time.perf_counter() - start_time,
        4
    )

    result = {
        "question": question,
        "route": route,
        "answer": "\n\n".join(answer),
        "sources": list(set(sources)),
        "time_taken": elapsed_time
    }

    print("\nQuestion:", question)
    print("Route:", route)
    print("Answer:", result["answer"])
    print("Sources:", result["sources"])
    print("Time:", elapsed_time, "seconds")

    return result
