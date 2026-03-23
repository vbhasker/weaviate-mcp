import tiktoken

_enc = tiktoken.get_encoding("cl100k_base")


def chunk(text: str, size: int = 500, overlap: int = 50) -> list[str]:
    tokens = _enc.encode(text)
    chunks: list[str] = []
    start = 0

    while start < len(tokens):
        end = min(start + size, len(tokens))
        chunk_tokens = tokens[start:end]
        chunks.append(_enc.decode(chunk_tokens))
        if end == len(tokens):
            break
        start += size - overlap

    return chunks
