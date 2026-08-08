from src.foundry import get_foundry_manager


CHAT_MODEL_ALIAS = "phi-4-mini"

_chat_model = None
_chat_client = None


def initialize_chat_model() -> None:
    """
    Phi-4 Mini modelini bulur, gerekirse indirir ve yükler.
    """

    global _chat_model
    global _chat_client

    if _chat_client is not None:
        return

    manager = get_foundry_manager()

    for catalog_model in manager.catalog.list_models():
        if catalog_model.alias.lower() == CHAT_MODEL_ALIAS.lower():
            _chat_model = catalog_model
            break

    if _chat_model is None:
        raise RuntimeError(
            f"Chat modeli bulunamadı: {CHAT_MODEL_ALIAS}"
        )

    print("Chat modeli seçildi:", _chat_model.alias)

    if not _chat_model.is_cached:
        print("Chat modeli indiriliyor...")

        _chat_model.download(
            progress_callback=lambda progress: print(
                f"İndirme: %{progress:.1f}",
                end="\r",
                flush=True,
            )
        )

        print("\nChat modeli indirildi.")
    else:
        print("Chat modeli zaten bilgisayarda mevcut.")

    print("Chat modeli yükleniyor...")
    _chat_model.load()

    _chat_client = _chat_model.get_chat_client()

    print("Chat modeli hazır.")


def generate_answer(
    question: str,
    context: str,
) -> str:
    """
    Verilen bağlamı kullanarak kullanıcı sorusunu cevaplar.
    """

    if not question.strip():
        raise ValueError("Soru boş olamaz.")

    if not context.strip():
        raise ValueError("Bağlam boş olamaz.")

    initialize_chat_model()

    system_prompt = """
Sen yerel belgelerden cevap veren bir RAG asistanısın.

Kurallar:
- Yalnızca verilen bağlamdaki bilgileri kullan.
- Bağlamda cevap bulunmuyorsa açıkça bilginin bulunmadığını söyle.
- Bilgi uydurma.
- Cevabı kısa ve anlaşılır ver.
- Sadece sorunun cevabını yaz.
- Kaynak, dosya adı, chunk numarası veya similarity skoru yazma.
- "Source:" veya "Kaynak:" şeklinde bir bölüm oluşturma.
""".strip()

    user_prompt = f"""
BAĞLAM:

{context}

SORU:

{question}
""".strip()

    response = _chat_client.complete_chat(
        [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ]
    )

    return response.choices[0].message.content