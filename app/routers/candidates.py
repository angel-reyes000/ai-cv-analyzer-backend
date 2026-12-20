from fastapi import APIRouter, Depends, HTTPException, Path, Response
from typing import Annotated
from app.database.db import get_db
from app.routers.auth import authUser
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas import UpdateCandidate
import json
from datetime import datetime

candidatesRouter = APIRouter(prefix="/candidates", tags=["candidates"])

# Todas las columnas de candidates menos cv_file: el PDF es binario (no se puede devolver en JSON)
# y solo se lee en getCandidateCv.
CANDIDATE_COLUMNS = """
    id, name, last_name, status, role, time_experience, compability, job_vacancy_id, saved,
    experience, technical_skills, certifications, specific_knowledges, education, languages,
    location, contact, note, user_id, updated_at, file_hash, privacy_accepted_at
"""

@candidatesRouter.get("/getCandidates")
def getCandidates(db: Session = Depends(get_db), authUser = Depends(authUser)):
    try:

        query = f"""
            SELECT {CANDIDATE_COLUMNS} FROM candidates
            WHERE user_id = :user_id
        """

        value = {"user_id": authUser["id"]}

        response = db.execute(text(query), value)

        data = response.mappings().all()

        return data

    except Exception as e:
        print(f"Error in getCandidates: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to get candidates.")    

@candidatesRouter.get("/getCandidateCv/{id}")
def getCandidateCv(id: Annotated[int, Path(gt=0)], db: Session = Depends(get_db), dataUser = Depends(authUser)):
    try:
        query = """
            SELECT cv_file FROM candidates
            WHERE id = :id AND user_id = :user_id;
        """

        values = {"id": id, "user_id": dataUser["id"]}

        response = db.execute(text(query), values)

        data = response.mappings().first()

        if not data:
            raise HTTPException(status_code=404, detail="Candidate not found.")

        # Los candidatos analizados antes de existir cv_file no tienen el PDF guardado.
        if not data["cv_file"]:
            raise HTTPException(status_code=404, detail="The original CV of this candidate is not available.")

        return Response(content=bytes(data["cv_file"]), media_type="application/pdf")

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in getCandidateCv: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to get the original CV.")

def postCandidates(db: Session, list_candidates, file_hashes = None, privacy_accepted_at = None, cv_files = None):
    # file_hashes: SHA-256 de cada PDF (mismo orden que list_candidates), evita CVs repetidos.
    # privacy_accepted_at: cuando se confirmo el aviso de privacidad de estos candidatos.
    # cv_files: contenido (bytes) de cada PDF original (mismo orden que list_candidates).
    file_hashes = file_hashes or [None] * len(list_candidates)
    cv_files = cv_files or [None] * len(list_candidates)

    query = f"""INSERT INTO candidates (
                    name, 
                    last_name, 
                    status, 
                    role, 
                    time_experience, 
                    compability, 
                    job_vacancy_id, 
                    saved, 
                    experience,
                    technical_skills, 
                    certifications, 
                    specific_knowledges, 
                    education,
                    languages,
                    location, 
                    contact,
                    user_id,
                    file_hash,
                    privacy_accepted_at,
                    cv_file
                )
                VALUES (
                    :name, 
                    :last_name, 
                    :status, 
                    :role, 
                    :time_experience, 
                    :compability, 
                    :job_vacancy_id, 
                    :saved, 
                    :experience,
                    :technical_skills, 
                    :certifications,                      
                    :specific_knowledges, 
                    :education,
                    :languages,
                    :location, 
                    :contact,
                    :user_id,
                    :file_hash,
                    :privacy_accepted_at,
                    :cv_file
                )
                RETURNING {CANDIDATE_COLUMNS};
            """

    inserted = []

    for candidate, file_hash, cv_file in zip(list_candidates, file_hashes, cv_files):
        values = {
            "name": candidate.name,
            "last_name": candidate.last_name,
            "status": candidate.status,
            "role": candidate.role,
            "time_experience": candidate.time_experience,
            "compability": candidate.compability,
            "job_vacancy_id": candidate.job_vacancy_id,
            "saved": candidate.saved,
            "experience": json.dumps([e.model_dump() for e in candidate.experience], ensure_ascii=False),
            "technical_skills": candidate.technical_skills,
            "certifications": candidate.certifications,
            "languages": candidate.languages,
            "specific_knowledges": candidate.specific_knowledges,
            "education": json.dumps([e.model_dump() for e in candidate.education], ensure_ascii=False),
            "languages": json.dumps([e.model_dump() for e in candidate.languages], ensure_ascii=False),
            "location": candidate.location,
            "contact": json.dumps([e.model_dump() for e in candidate.contact], ensure_ascii=False),
            "user_id": candidate.user_id,
            "file_hash": file_hash,
            "privacy_accepted_at": privacy_accepted_at,
            "cv_file": cv_file,
        }

        response = db.execute(text(query), values)
        inserted.append(response.mappings().first())

    return inserted

@candidatesRouter.put("/updateCandidate")
def updateCandidate(candidate: UpdateCandidate, db: Session = Depends(get_db), dataUser = Depends(authUser)):
    try:
        # El status debe existir en el catalogo de la tabla status.
        statusExists = db.execute(text("SELECT 1 FROM status WHERE status = :status"), {"status": candidate.status}).first()

        if not statusExists:
            raise HTTPException(status_code=400, detail="Invalid status.")

        query = f"""
            UPDATE candidates
            SET status = :status,
            saved = :saved,
            note = :note,
            updated_at = :updated_at
            WHERE id = :id AND user_id = :user_id
            RETURNING {CANDIDATE_COLUMNS};
        """

        updated_at = datetime.now()

        values = {
            "id": candidate.id, 
            "status": candidate.status, 
            "saved": candidate.saved, 
            "note": candidate.note,
            "updated_at": updated_at,
            "user_id": dataUser["id"]
        }
        print("VALUES UPDATE: ", values)

        response = db.execute(text(query), values)

        data = response.mappings().first()
        print("UPDATE CANDIDATE: ", data)

        if not data:
            db.rollback()
            raise HTTPException(status_code=404, detail="Candidate not found.")

        db.commit()

        return data

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error in updateCandidate: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to update candidate.")

@candidatesRouter.delete("/deleteCandidate/{id}")
def deleteCandidate(id: Annotated[int, Path(gt=0)], db: Session = Depends(get_db), dataUser = Depends(authUser)):
    try:
        query = """
            DELETE FROM candidates
            WHERE id = :id AND user_id = :user_id
            RETURNING id;
        """

        values = {"id": id, "user_id": dataUser["id"]}

        response = db.execute(text(query), values)

        data = response.mappings().first()

        if not data:
            db.rollback()
            raise HTTPException(status_code=404, detail="Candidate not found.")

        db.commit()

        return data

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error in deleteCandidate: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to delete candidate.")

@candidatesRouter.get("/getSavedCandidates")
def getSavedCandidates(db: Session = Depends(get_db), authUser = Depends(authUser)):
    try:

        query = """
            SELECT c.id,
                c.name,
                c.last_name,
                c.status,
                c.role,
                c.time_experience,
                c.compability,
                c.job_vacancy_id,
                c.saved,
                c.experience,
                c.technical_skills,
                c.certifications,
                c.specific_knowledges,
                c.education,
                c.languages,
                c.location,
                c.contact,
                c.note,
                c.user_id,
                c.updated_at, 
                j.title                
            FROM candidates c
            LEFT JOIN job_vacancy j ON c.job_vacancy_id = j.id
            WHERE c.user_id = :user_id AND c.saved = true;
        """

        value = {"user_id": authUser["id"]}

        response = db.execute(text(query), value)

        data = response.mappings().all()

        return data

    except Exception as e:
        print(f"Error in getSavedCandidates: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to get saved candidates.") 