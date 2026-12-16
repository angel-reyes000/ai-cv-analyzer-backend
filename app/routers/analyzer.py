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
from dotenv import load_dotenv
import os
import json

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

analyzerRouter = APIRouter(prefix="/analyzer", tags=["analyzer"])

prompt_template = ChatPromptTemplate.from_messages([
    ("system", "Tienes esta vacante: {vacancy}"),
    ("human", """
        Estos son datos del candidato: {dataCandidate} \n 
        En base a la informacion del candidato, completa el siguiente json y solamente retorna eso: \n
        {{
            "name": <replazar>,
            "last_name": <replazar>,
            "status": "new",
            "role": <replazar>,
            "time_experience": <replazar> years/months,
            "compability": <remplazar por el nivel de compatibilidad entre la vacante y este perfil (entero)>,
            "job_vacancy_id": <remplazar por el de la vacante (entero)>,
            "experience": <replazar en forma de lista de objetos, cada objeto con: 
                {{  
                    'title': <titulo de la experiencia>,
                    'start_year': <año de inicio>,
                    'end_year': <año final>,
                    'description': <replazar en forma de lista>
                }}
            >
            "saved": false,
            "technical_skills": <replazar en forma de lista>,
            "certifications": <replazar en forma de lista>,
            "languages": <replazar en forma de lista>,
            "specific_knowledges": <replazar en forma de lista>,
            "location": <replazar>,
            "user_id": {user_id}
        }}
    """)
])

@analyzerRouter.post("/uploadDocuments")
async def uploadDocuments (data: Annotated[str, Form()], files: list[UploadFile], db: Session = Depends(get_db), dataUser = Depends(authUser)):
    try:
        llm = init_chat_model("deepseek-flash", temperature=0)

        list_candidates = []

        for f in files:
            content = await f.read()
            blob = Blob.from_data(content, path=f.filename)
            pages = PyPDFParser().parse(blob)

            for p in pages:
                text = p.page_content

                chain = prompt_template | llm
                
                response = chain.invoke({"vacancy": data, "dataCandidate": text, "user_id": dataUser["id"]})
                print("RESPONSE FROM LLM: ", response.content)

                json_data = json.loads(response.content)

                list_candidates.append(json_data)

        postCandidates(db, list_candidates)
        db.commit()

        print("LIST_CANDIDATES: ", list_candidates)

        return list_candidates

    except Exception as e:
        db.rollback()
        print(f"Error in uploadDocuments: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to process documents.")