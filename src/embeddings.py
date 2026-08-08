from src.foundry import get_foundry_manager


EMBEDDING_MODEL_ALIAS = "qwen3-embedding-0.6b"

_embedding_model = None
_embedding_client = None


def initialize_embedding_model() -> None:
    global _embedding_model
    global _embedding_client

    if _embedding_client is not None:
        return

    manager = get_foundry_manager()

    for catalog_model in manager.catalog.list_models():
        if catalog_model.alias.lower() == EMBEDDING_MODEL_ALIAS.lower():
            _embedding_model = catalog_model
            break

    if _embedding_model is None:
        raise RuntimeError(
            f"Embedding modeli bulunamadı: {EMBEDDING_MODEL_ALIAS}"
        )

    print("Embedding modeli seçildi:", _embedding_model.alias)

    if not _embedding_model.is_cached:
        print("Embedding modeli indiriliyor...")

        _embedding_model.download(
            progress_callback=lambda progress: print(
                f"İndirme: %{progress:.1f}",
                end="\r",
                flush=True,
            )
        )

        print("\nEmbedding modeli indirildi.")
    else:
        print("Embedding modeli zaten bilgisayarda mevcut.")

    print("Embedding modeli yükleniyor...")
    _embedding_model.load()

    _embedding_client = _embedding_model.get_embedding_client()

    print("Embedding modeli hazır.")


def get_embedding(text: str) -> list[float]:
    if not text.strip():
        raise ValueError("Embedding üretilecek metin boş olamaz.")

    initialize_embedding_model()

    response = _embedding_client.generate_embeddings([text])

    return response.data[0].embedding


def get_embeddings(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    cleaned_texts = [
        text
        for text in texts
        if text.strip()
    ]

    if not cleaned_texts:
        return []

    initialize_embedding_model()

    response = _embedding_client.generate_embeddings(cleaned_texts)

    return [
        item.embedding
        for item in response.data
    ]


if __name__ == "__main__":
    test_text = "A proposition is either true or false."

    vector = get_embedding(test_text)

    print("\nTest metni:")
    print(test_text)

    print("\nVektör uzunluğu:")
    print(len(vector))

    print("\nİlk 10 değer:")
    print(vector[:10])