import json
import sqlite3
from pathlib import Path


DATABASE_PATH = Path("database/rag.db")


def get_connection() -> sqlite3.Connection:
    """
    SQLite veritabanına bağlantı oluşturur.
    """
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DATABASE_PATH)


def create_database() -> None:
    """
    Chunk tablosunu oluşturur.

    embedding alanı, 1024 elemanlı vektörü
    JSON metni olarak saklar.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            chunk_index INTEGER NOT NULL,
            content TEXT NOT NULL,
            character_count INTEGER NOT NULL,
            embedding TEXT
        )
        """
    )

    # Eski rag.db dosyasında embedding sütunu yoksa ekle.
    cursor.execute("PRAGMA table_info(chunks)")
    columns = {
        row[1]
        for row in cursor.fetchall()
    }

    if "embedding" not in columns:
        cursor.execute(
            "ALTER TABLE chunks ADD COLUMN embedding TEXT"
        )

    connection.commit()
    connection.close()


def save_chunks_to_database(
    chunk_records: list[dict]
) -> None:
    """
    Bir PDF'ye ait eski kayıtları siler ve
    güncel chunk kayıtlarını yeniden ekler.
    """
    if not chunk_records:
        return

    connection = get_connection()
    cursor = connection.cursor()

    source = chunk_records[0]["source"]

    cursor.execute(
        "DELETE FROM chunks WHERE source = ?",
        (source,)
    )

    for record in chunk_records:
        embedding = record.get("embedding")

        embedding_json = (
            json.dumps(embedding)
            if embedding is not None
            else None
        )

        cursor.execute(
            """
            INSERT INTO chunks (
                source,
                chunk_index,
                content,
                character_count,
                embedding
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                record["source"],
                record["chunk_index"],
                record["content"],
                record["character_count"],
                embedding_json
            )
        )

    connection.commit()
    connection.close()


def get_database_chunk_count() -> int:
    """
    Veritabanındaki toplam chunk sayısını döndürür.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM chunks")
    result = cursor.fetchone()

    connection.close()

    return result[0]


def get_chunks_without_embeddings() -> list[dict]:
    """
    Henüz embedding oluşturulmamış chunk'ları getirir.
    """
    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            source,
            chunk_index,
            content,
            character_count
        FROM chunks
        WHERE embedding IS NULL
        """
    )

    rows = cursor.fetchall()
    connection.close()

    return [
        dict(row)
        for row in rows
    ]


def update_chunk_embedding(
    chunk_id: int,
    embedding: list[float]
) -> None:
    """
    Belirli bir chunk'ın embedding vektörünü kaydeder.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE chunks
        SET embedding = ?
        WHERE id = ?
        """,
        (
            json.dumps(embedding),
            chunk_id
        )
    )

    connection.commit()
    connection.close()


def get_all_chunks_with_embeddings() -> list[dict]:
    """
    Embedding'i bulunan bütün chunk'ları getirir.
    Retrieval aşamasında kullanılacaktır.
    """
    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            source,
            chunk_index,
            content,
            character_count,
            embedding
        FROM chunks
        WHERE embedding IS NOT NULL
        """
    )

    rows = cursor.fetchall()
    connection.close()

    chunks = []

    for row in rows:
        chunk = dict(row)
        chunk["embedding"] = json.loads(
            chunk["embedding"]
        )
        chunks.append(chunk)

    return chunks


if __name__ == "__main__":
    create_database()

    print(
        "Veritabanındaki toplam chunk sayısı:",
        get_database_chunk_count()
    )

    print(
        "Embedding bekleyen chunk sayısı:",
        len(get_chunks_without_embeddings())
    )