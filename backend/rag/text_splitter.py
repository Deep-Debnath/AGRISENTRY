
def split_documents(documents, chunk_size=1000, overlap=150):
    chunks = []

    for document in documents:
        text = document["text"]

        start = 0

        while start < len(text):
            end = start + chunk_size

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "page": document["page"],
                    "text": chunk_text
                })

            start += chunk_size - overlap

    return chunks
