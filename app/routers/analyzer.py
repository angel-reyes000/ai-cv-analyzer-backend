from fastapi import APIRouter, HTTPException, UploadFile, Form, Depends
from langchain_core.documents.base import Blob
from langchain_community.document_loaders.parsers import PyPDFParser
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from app.routers.candidates import postCandidates
from app.database.db import get_db
from sqlalchemy.orm import Session
from app.routers.auth import authUser
from typing import Annotated
from app.schemas import Candidate
from dotenv import load_dotenv
from sqlalchemy import text
from datetime import datetime, timezone
import hashlib
import os
import json

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

analyzerRouter = APIRouter(prefix="/analyzer", tags=["analyzer"])

prompt_template = ChatPromptTemplate.from_messages([
    ("system", "Tienes esta vacante: {vacancy}"),
    ("human", """
        Estos son datos del candidato: {dataCandidate}\n 
        En base a la informacion del candidato, rellena el formato dado. 
        Id de usuario: {user_id}\n
        Reglas:
            - Siempre sigue estas reglas.
            - No inventes datos, si no existe, marcalo como 'na' o un 0 si es int, excepto para 'job_vacancy_id' si no existe o tiene cero hazlo null.
            - Copia exactamente la informacion del candidato como el la escribio.
            - No mezcles informacion.
            - Maximo 10 certificaciones, las mas relevantes para la vacante.
            - Maximo 15 Technical skills, las mas relevantes para la vacante.
            - Maximo 10 Specific kwnoledges, las mas relevantes para la vacante.
            - Maximo 3 descripciones por cada experiencia, las mas relevantes para la vacante.
            - Si no tienes una vacante, simplemente destaca lo mas relevante del candidato.
    """)
])

PDF_CONTENT_TYPES = {"application/pdf", "application/x-pdf", "application/octet-stream"}

async def validateDocuments(files: list[UploadFile], db: Session, user_id: int):
    """Solo PDFs validos y no repetidos (ni en la misma peticion ni ya analizados por el usuario).
    Devuelve [(file, content, sha256)] o lanza HTTPException 400 con la lista de errores."""
    errors = []
    documents = []
    seen_hashes = {}

    for f in files:
        name = f.filename or "file"
        content = await f.read()

        if not name.lower().endswith(".pdf") or (f.content_type and f.content_type not in PDF_CONTENT_TYPES) or not content.startswith(b"%PDF-"):
            errors.append(f"{name}: only PDF files are allowed.")
            continue

        file_hash = hashlib.sha256(content).hexdigest()

        if file_hash in seen_hashes:
            errors.append(f"{name}: duplicated file (same as {seen_hashes[file_hash]}).")
            continue

        seen_hashes[file_hash] = name
        documents.append((f, content, file_hash))

    if documents:
        query = """
            SELECT file_hash FROM candidates
            WHERE user_id = :user_id AND file_hash = ANY(:hashes);
        """
        existing = {row[0] for row in db.execute(text(query), {"user_id": user_id, "hashes": list(seen_hashes)})}

        for f, _, file_hash in documents:
            if file_hash in existing:
                errors.append(f"{f.filename}: this CV was already analyzed.")

    if errors:
        raise HTTPException(status_code=400, detail=errors)

    if not documents:
        raise HTTPException(status_code=400, detail=["Upload at least one PDF file."])

    return documents

@analyzerRouter.post("/uploadDocuments")
async def uploadDocuments (data: Annotated[str, Form()], files: list[UploadFile], privacy_accepted: Annotated[bool, Form()] = False, db: Session = Depends(get_db), dataUser = Depends(authUser)):
    try:
        # Sin el aviso de privacidad aceptado no se lee ningun CV ni se envia al LLM.
        if not privacy_accepted:
            raise HTTPException(status_code=400, detail=["Confirm that the candidates accepted the privacy notice."])

        privacy_accepted_at = datetime.now(timezone.utc)

        # Valida todos los archivos antes de llamar al LLM.
        documents = await validateDocuments(files, db, dataUser["id"])

        llm = init_chat_model("deepseek-flash", temperature=0)
        structured_output_llm = llm.with_structured_output(Candidate)

        list_candidates = []

        for f, content, file_hash in documents:
            blob = Blob.from_data(content, path=f.filename)
            pages = PyPDFParser().parse(blob)

            dataCandidate = ""
            for p in pages:
                dataCandidate += p.page_content

            chain = prompt_template | structured_output_llm
            
            response = chain.invoke({"vacancy": data, "dataCandidate": dataCandidate, "user_id": dataUser["id"]})
            print("RESPONSE FROM LLM: ", response)

            # El candidato siempre pertenece al usuario autenticado (users.id).
            response.user_id = dataUser["id"]

            list_candidates.append(response)

        # Devuelve las filas insertadas (con id) para poder editarlas/borrarlas desde el frontend.
        inserted_candidates = postCandidates(db, list_candidates, [file_hash for _, _, file_hash in documents], privacy_accepted_at, [content for _, content, _ in documents])
        db.commit()

        return inserted_candidates

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        print(f"Error in uploadDocuments: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to process documents.")