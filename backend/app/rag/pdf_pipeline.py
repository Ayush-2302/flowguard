from app.rag.pg_vectordb import load_vector_db, get_pg_collection_metadata, scoped_collection_name
from app.embeddings.embedder import get_embeddings
from app.services.llm import LLMService
from app.utils.prompt import build_rag_prompt
import logging

logger = logging.getLogger(__name__)

def run_rag(question: str, file_name: str, user_id: str = None, username: str = None):
    logger.info(f"Starting RAG query for file: {file_name} (User: {username or user_id})")

    # Use a per-owner physical collection and only allow a verified legacy collection.
    collection_name = scoped_collection_name(file_name, user_id)
    meta = get_pg_collection_metadata(collection_name)
    if not meta:
        collection_name = file_name
        meta = get_pg_collection_metadata(collection_name)
    if not meta or str(meta.get("user_id")) != str(user_id):
        raise PermissionError("Document is unavailable in your workspace")

    embeddings = get_embeddings()
    llm = LLMService.get_llm()

    db = load_vector_db(embeddings, collection_name=collection_name)
    retriever = db.as_retriever(search_kwargs={"k": 3})

    docs = retriever.invoke(question)
    context = "\n\n---\n\n".join([doc.page_content for doc in docs])

    prompt = build_rag_prompt(question, context)
    answer = llm.invoke(prompt)

    return answer, docs
