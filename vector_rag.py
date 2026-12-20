from rag_service import ask_question


def main():
    question = input("Ask a question: ").strip()
    if not question:
        print("Please enter a question.")
        return

    result = ask_question(question)
    print("\nAI Answer:")
    print(result["answer"])
    if result["sources"]:
        print("\nRetrieved sources:")
        for source in result["sources"]:
            print(f"{source['file']} | Page {source['page']} | Similarity: {source['score']:.4f}")


if __name__ == "__main__":
    main()
