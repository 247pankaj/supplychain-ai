import re


def split_text_into_chunks(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> list[str]:
    """
    Split document text into overlapping chunks.

    Prefer paragraph, sentence and word boundaries.
    Fall back to character boundaries when necessary.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    if not text or not text.strip():
        return []

    text = text.strip()
    chunks = []
    start = 0

    while start < len(text):
        hard_end = min(start + chunk_size, len(text))

        if hard_end == len(text):
            end = hard_end
        else:
            minimum_end = start + chunk_size // 2

            # Prefer paragraph boundaries.
            end = text.rfind("\n\n", minimum_end, hard_end)

            if end != -1:
                end += 2
            else:
                # Then prefer line boundaries.
                end = text.rfind("\n", minimum_end, hard_end)

                if end != -1:
                    end += 1
                else:
                    # Then prefer sentence boundaries.
                    matches = list(
                        re.finditer(
                            r"(?<=[.!?])\s+",
                            text[minimum_end:hard_end],
                        )
                    )

                    if matches:
                        end = minimum_end + matches[-1].end()
                    else:
                        # Finally prefer word boundaries.
                        end = text.rfind(" ", minimum_end, hard_end)

                        if end != -1:
                            end += 1
                        else:
                            # No suitable boundary: split at character limit.
                            end = hard_end

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == len(text):
            break

        next_start = max(start + 1, end - overlap)

        # Avoid starting the next chunk in the middle of a word.
        while next_start < end and not text[next_start].isspace():
            next_start += 1

        while next_start < len(text) and text[next_start].isspace():
            next_start += 1

        start = next_start

    return chunks
