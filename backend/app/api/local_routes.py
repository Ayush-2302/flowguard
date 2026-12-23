"""Local document ingestion and extractive retrieval for the runnable demo.

The existing integration routes remain available with FLOWGUARD_MODE=integrations.
The local release never connects to a database or LLM outside the workstation.
"""

import io
import re
from pathlib import PurePosixPath
from zipfile import ZipFile

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pypdf import PdfReader

from app.database.local_store import connection
from app.schemas.request import QuestionRequest, QuestionWithFileRequest
from app.services.auth import get_current_user


router = APIRouter(prefix="/api", tags=["Local document retrieval"])
MAX_UPLOAD = 10 * 1024 * 1024
MAX_TEXT = 200_000
STOP_WORDS = set("a an and are as at be by for from how i in is it of on or that the this to was what when where which who why with you".split())


def extract_text(data, filename):
    extension = PurePosixPath(filename).suffix.lower()
    if extension in {".txt", ".csv"}:
        return data.decode("utf-8-sig")
    if extension == ".html":
        from bs4 import BeautifulSoup
        return BeautifulSoup(data, "html.parser").get_text(" ", strip=True)
    if extension == ".pdf":
        return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages[:100])
    if extension in {".docx", ".xlsx"}:
        with ZipFile(io.BytesIO(data)) as archive:
            if sum(entry.file_size for entry in archive.infolist()) > 50 * 1024 * 1024:
                raise HTTPException(413, "Document expands beyond the local limit")
        if extension == ".docx":
            import docx2txt
            return docx2txt.process(io.BytesIO(data))
        from openpyxl import load_workbook
        workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        try:
            return "\n".join(" ".join(str(cell) for cell in row if cell is not None) for sheet in workbook.worksheets for row in sheet.iter_rows(values_only=True))
        finally:
            workbook.close()
    raise HTTPException(415, "Local release supports PDF, TXT, HTML, CSV, DOCX and XLSX")


@router.get("/collections")
def collections(user=Depends(get_current_user)):
    result = {"mongo": [], "postgres": []}
    with connection() as db:
        for row in db.execute("SELECT database_name,filename FROM documents WHERE owner_id=? ORDER BY filename", (user["id"],)):
            result[row["database_name"]].append(row["filename"])
    return result


@router.post("/upload")
async def upload(file: UploadFile = File(...), database: str = Form(...), user=Depends(get_current_user)):
    if database not in {"mongo", "postgres"}:
        raise HTTPException(400, "Unknown document workspace")
    # Keep only the basename; file contents are never written to an arbitrary path.
    filename = PurePosixPath((file.filename or "").replace("\\", "/")).name
    if not filename or len(filename) > 200:
        raise HTTPException(400, "Invalid filename")
    data = await file.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "Document exceeds 10 MB")
    try:
        text = extract_text(data, filename)
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(422, "Could not extract text from this document") from error
    text = text.strip()
    if not text:
        raise HTTPException(422, "Document contains no extractable text")
    if len(text) > MAX_TEXT:
        raise HTTPException(413, "Extracted document exceeds the local text limit")
    with connection() as db:
        db.execute("INSERT INTO documents VALUES(?,?,?,?) ON CONFLICT(owner_id,database_name,filename) DO UPDATE SET content=excluded.content", (user["id"], database, filename, text))
    return {"message": f"Successfully indexed {filename} in the local {database} workspace", "uploaded_by": user["username"]}


def words(text):
    return set(re.findall(r"\w+", text.casefold())) - STOP_WORDS


def retrieve(question, namespace, filename, owner_id):
    question = question.strip()
    if not question or len(question) > 2000:
        raise HTTPException(400, "Question must contain 1 to 2000 characters")
    terms = words(question)
    with connection() as db:
        rows = db.execute("SELECT filename,content FROM documents WHERE owner_id=? AND database_name=? AND (? IS NULL OR filename=?)", (owner_id, namespace, filename, filename)).fetchall()
    if filename and not rows:
        raise HTTPException(403, "Document is unavailable in your workspace")
    matches = []
    for row in rows:
        # Overlapping bounded chunks ensure a term near a split remains discoverable.
        content = row["content"]
        for offset in range(0, len(content), 650):
            chunk = content[offset:offset + 700]
            score = len(terms & words(chunk))
            if score:
                matches.append((score, row["filename"], offset, chunk))
    matches.sort(key=lambda match: (-match[0], match[1], match[2]))
    selected = matches[:3]
    if not selected:
        return {"query": question, "answer": "No matching text was found in your indexed documents. Try a different question or upload a relevant document.", "sources": []}
    passages = [f"[{number}] {chunk.strip()}" for number, (_, _, _, chunk) in enumerate(selected, 1)]
    return {"query": question, "answer": "Relevant passages from your documents (local extractive mode):\n\n" + "\n\n".join(passages), "sources": [
        {"content": chunk[:200], "metadata": {"source": name, "chunk_index": offset // 650, "score": score}}
        for score, name, offset, chunk in selected
    ]}


@router.post("/ask")
def ask(request: QuestionRequest, user=Depends(get_current_user)):
    return retrieve(request.question, "mongo", request.collection_name, user["id"])


@router.post("/pdf-query")
def pdf_query(request: QuestionWithFileRequest, user=Depends(get_current_user)):
    return retrieve(request.query, "postgres", request.file_name, user["id"])
