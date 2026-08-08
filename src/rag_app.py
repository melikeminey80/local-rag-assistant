from src.chat import generate_answer
from src.retrieval import retrieve


def build_context(results: list[dict]) -> str:
    context_parts = []

    for result in results:
        context_parts.append(
            (
                f"Kaynak: {result['source']}\n"
                f"Chunk: {result['chunk_index']}\n"
                f"İçerik:\n{result['content']}"
            )
        )

    return "\n\n---\n\n".join(context_parts)


def answer_question_with_sources(
    question: str
) -> tuple[str, list[dict]]:

    results = retrieve(question, top_k=3)

    context = build_context(results)

    answer = generate_answer(
        question=question,
        context=context,
    )

    return answer, results


def answer_question(question: str) -> str:
    answer, _ = answer_question_with_sources(question)
    return answer


def main() -> None:
    print("Local RAG Assistant")
    print("Çıkmak için 'exit' yaz.\n")

    while True:
        question = input("Sorun: ").strip()

        if question.lower() in {
            "exit",
            "quit",
            "çıkış",
        }:
            print("Program kapatıldı.")
            break

        if not question:
            continue

        try:
            answer, results = answer_question_with_sources(
                question
            )

            print("\nCevap:")
            print(answer)

            print("\nKaynaklar:")

            for result in results:
                print(
                    f"- {result['source']} "
                    f"(Chunk {result['chunk_index']}, "
                    f"score={result['score']:.3f})"
                )

            print()

        except Exception as error:
            print("\nHata:", error)
            print()


if __name__ == "__main__":
    main()