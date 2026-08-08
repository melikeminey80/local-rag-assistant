from src.database import (
    create_database,
    get_chunks_without_embeddings,
    update_chunk_embedding,
)
from src.embeddings import get_embeddings


BATCH_SIZE = 4


def main() -> None:
    create_database()

    chunks = get_chunks_without_embeddings()

    if not chunks:
        print("Embedding bekleyen chunk bulunamadı.")
        return

    print(f"Embedding üretilecek chunk sayısı: {len(chunks)}")

    completed_count = 0

    for batch_start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[batch_start:batch_start + BATCH_SIZE]

        texts = [
            chunk["content"]
            for chunk in batch
        ]

        print(
            f"\nEmbedding üretiliyor: "
            f"{batch_start + 1}-"
            f"{batch_start + len(batch)}"
        )

        embeddings = get_embeddings(texts)

        if len(embeddings) != len(batch):
            raise RuntimeError(
                "Üretilen embedding sayısı ile chunk sayısı eşleşmedi."
            )

        for chunk, embedding in zip(batch, embeddings):
            update_chunk_embedding(
                chunk_id=chunk["id"],
                embedding=embedding,
            )

            completed_count += 1

            print(
                f"Kaydedildi: Chunk {chunk['chunk_index']} "
                f"({chunk['source']})"
            )

    print(
        f"\nTamamlandı. "
        f"{completed_count} chunk embedding'i kaydedildi."
    )


if __name__ == "__main__":
    main()