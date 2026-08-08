import math

from src.database import get_all_chunks_with_embeddings
from src.embeddings import get_embedding


def cosine_similarity(
    vector1: list[float],
    vector2: list[float]
) -> float:
    if len(vector1) != len(vector2):
        raise ValueError("Vektörlerin boyutları aynı olmalıdır.")

    dot_product = sum(
        value1 * value2
        for value1, value2 in zip(vector1, vector2)
    )

    magnitude1 = math.sqrt(
        sum(value * value for value in vector1)
    )

    magnitude2 = math.sqrt(
        sum(value * value for value in vector2)
    )

    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0

    return dot_product / (magnitude1 * magnitude2)


def retrieve(
    question: str,
    top_k: int = 3
) -> list[dict]:
    if not question.strip():
        raise ValueError("Soru boş olamaz.")

    if top_k <= 0:
        raise ValueError("top_k sıfırdan büyük olmalıdır.")

    question_embedding = get_embedding(question)
    chunks = get_all_chunks_with_embeddings()

    if not chunks:
        raise RuntimeError(
            "Veritabanında embedding içeren chunk bulunamadı."
        )

    scored_chunks = []

    for chunk in chunks:
        similarity_score = cosine_similarity(
            question_embedding,
            chunk["embedding"]
        )

        scored_chunks.append(
            {
                "score": similarity_score,
                "id": chunk["id"],
                "source": chunk["source"],
                "chunk_index": chunk["chunk_index"],
                "content": chunk["content"],
            }
        )

    scored_chunks.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return scored_chunks[:top_k]


def main() -> None:
    question = "What is a proposition?"

    print("Soru:")
    print(question)

    results = retrieve(question, top_k=3)

    print("\nEn ilgili chunk'lar:")

    for rank, result in enumerate(results, start=1):
        print(f"\n--- Sonuç {rank} ---")
        print(f"Benzerlik skoru: {result['score']:.4f}")
        print(f"Kaynak: {result['source']}")
        print(f"Chunk: {result['chunk_index']}")
        print("\nMetin:")
        print(result["content"][:500])


if __name__ == "__main__":
    main()