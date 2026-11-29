from rag.vector_store import save_vector_store
from dotenv import load_dotenv

from rag.document_loader import load_pdf
from rag.text_splitter import split_documents
from rag.embedding import create_embeddings

load_dotenv()

pdf_path = "knowledge/agriculture/tom002.pdf"

documents = load_pdf(pdf_path)
chunks = split_documents(documents)

print("Total pages:", len(documents))
print("Total chunks:", len(chunks))

# Generate embeddings
embeddings = create_embeddings(chunks)
# Store embeddings in FAISS
save_vector_store(chunks, embeddings)

print("Total embeddings:", len(embeddings))
print("Vector dimensions:", len(embeddings[0]))
print("First 5 numbers:", embeddings[0][:5])
