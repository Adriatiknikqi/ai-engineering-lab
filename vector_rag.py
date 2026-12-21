from getpass import getpass
from fastapi import HTTPException

from rag_service import ask_question
from security import identify_company


def main():
    try:
        company = identify_company(getpass("Company API key: "))
    except HTTPException:
        print("Invalid API key.")
        return
    question = input("Ask a question: ").strip()
    if not 1 <= len(question) <= 1000:
        print("Enter 1 to 1000 characters.")
        return
    result = ask_question(company, question)
    print(result["answer"])
    for item in result["sources"]:
        print(f"{item['file']} | Page {item['page']} | Similarity: {item['score']:.4f}")


if __name__ == "__main__":
    main()
