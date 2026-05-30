from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text(text: str):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    return splitter.split_text(text)


def create_embeddings_for_documents(chunks):
    # Aquí se conectará el modelo de embeddings y ChromaDB.
    return {"chunks_count": len(chunks), "status": "pending_implementation"}
