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
         - No inventes datos, si no existe, marcalo como 'na' o un 0 si es int.
         - Copia exactamente la informacion del candidato como el la escribio.
         - No mezcles informacion.
    """)
])

@analyzerRouter.post("/uploadDocuments")
async def uploadDocuments (data: Annotated[str, Form()], files: list[UploadFile], db: Session = Depends(get_db), dataUser = Depends(authUser)):
    try:
        llm = init_chat_model("deepseek-flash", temperature=0)
        structured_output_llm = llm.with_structured_output(Candidate)

        list_candidates = []

        for f in files:
            content = await f.read()
            blob = Blob.from_data(content, path=f.filename)
            pages = PyPDFParser().parse(blob)

            dataCandidate = ""
            for p in pages:
                dataCandidate += p.page_content

            chain = prompt_template | structured_output_llm
            
            response = chain.invoke({"vacancy": data, "dataCandidate": dataCandidate, "user_id": dataUser["id"]})
            print("RESPONSE FROM LLM: ", response)

            list_candidates.append(response)

        postCandidates(db, list_candidates)
        db.commit()

        return list_candidates

    except Exception as e:
        db.rollback()
        print(f"Error in uploadDocuments: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to process documents.")