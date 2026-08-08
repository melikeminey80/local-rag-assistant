def split_text_into_chunks(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200
) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size sıfırdan büyük olmalıdır.")

    if overlap < 0:
        raise ValueError("overlap negatif olamaz.")

    if overlap >= chunk_size:
        raise ValueError("overlap, chunk_size değerinden küçük olmalıdır.")

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        target_end = min(start + chunk_size, text_length)
        end = target_end

        if target_end < text_length:
            search_start = start + chunk_size // 2
            candidate_text = text[search_start:target_end]

            separators = ["\n\n", "\n", ". ", "? ", "! ", " "]

            for separator in separators:
                separator_position = candidate_text.rfind(separator)

                if separator_position != -1:
                    end = (
                        search_start
                        + separator_position
                        + len(separator)
                    )
                    break

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = max(0, end - overlap)

        while (
            next_start < end
            and next_start > 0
            and not text[next_start - 1].isspace()
        ):
            next_start += 1

        if next_start <= start:
            next_start = end

        start = next_start

    return chunks


if __name__ == "__main__":
    print(split_text_into_chunks("abcdefghij", 5, 1))