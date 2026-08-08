from pathlib import Path

from pypdf import PdfReader

from src.chunking import split_text_into_chunks
from src.database import (
    create_database,
    save_chunks_to_database,
)
from src.embeddings import get_embeddings


DATA_FOLDER = Path("data")


def read_pdf(file_path: Path) -> str:
    reader = PdfReader(file_path)
    pages_text = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text:
            pages_text.append(text)
        else:
            print(
                f"Uyarı: {page_number}. sayfadan "
                "metin çıkarılamadı."
            )

    return "\n".join(pages_text)


def process_pdf(file_path: Path) -> int:
    """
    Tek bir PDF'i okur, chunk'lara böler,
    embedding üretir ve veritabanına kaydeder.

    İşlenen chunk sayısını döndürür.
    """

    create_database()

    print(f"Okunuyor: {file_path.name}")

    document_text = read_pdf(file_path)

    if not document_text.strip():
        raise ValueError(
            f"{file_path.name} dosyasından metin çıkarılamadı."
        )

    chunks = split_text_into_chunks(document_text)

    if not chunks:
        raise ValueError("PDF'den hiçbir chunk oluşturulamadı.")

    print(f"Toplam chunk sayısı: {len(chunks)}")
    print("Embedding'ler oluşturuluyor...")

    embeddings = get_embeddings(chunks)

    if len(embeddings) != len(chunks):
        raise RuntimeError(
            "Embedding sayısı ile chunk sayısı eşleşmedi."
        )

    chunk_records = []

    for index, (chunk, embedding) in enumerate(
        zip(chunks, embeddings),
        start=1,
    ):
        chunk_records.append(
            {
                "source": file_path.name,
                "chunk_index": index,
                "content": chunk,
                "character_count": len(chunk),
                "embedding": embedding,
            }
        )

    save_chunks_to_database(chunk_records)

    print(
        f"{file_path.name}: "
        f"{len(chunk_records)} chunk kaydedildi."
    )

    return len(chunk_records)


def process_all_pdfs() -> None:
    DATA_FOLDER.mkdir(parents=True, exist_ok=True)

    pdf_files = list(DATA_FOLDER.glob("*.pdf"))

    if not pdf_files:
        print("data klasöründe PDF bulunamadı.")
        return

    for file_path in pdf_files:
        process_pdf(file_path)


if __name__ == "__main__":
    process_all_pdfs()