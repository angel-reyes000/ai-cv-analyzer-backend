from fastapi import APIRouter, Depends, HTTPException
from app.database.db import get_db
from app.routers.auth import authUser
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas import UpdateCandidate
import json
from datetime import datetime

candidatesRouter = APIRouter(prefix="/candidates", tags=["candidates"])

@candidatesRouter.get("/getCandidates")
def getCandidates(db: Session = Depends(get_db), authUser = Depends(authUser)):
    try:

        query = """
            SELECT * FROM candidates
            WHERE user_id = :user_id
        """

        value = {"user_id": authUser["id"]}

        response = db.execute(text(query), value)

        data = response.mappings().all()

        return data

    except Exception as e:
        print(f"Error in getCandidates: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to get candidates.")    

def postCandidates(db: Session, list_candidates):    
    query = """INSERT INTO candidates (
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
                    user_id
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
                    :user_id
                )
                RETURNING *;
            """

    for candidate in list_candidates:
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
        }

        db.execute(text(query), values)

@candidatesRouter.put("/updateCandidate")
def updateCandidate(candidate: UpdateCandidate, db: Session = Depends(get_db), dataUser = Depends(authUser)):
    try:
        query = """
            UPDATE candidates
            SET status = :status,
            saved = :saved,            
            note = :note,
            updated_at = :updated_at
            WHERE id = :id
            RETURNING *;
        """

        updated_at = datetime.now()

        values = {
            "id": candidate.id, 
            "status": candidate.status, 
            "saved": candidate.saved, 
            "note": candidate.note, 
            "updated_at": updated_at
        }
        print("VALUES UPDATE: ", values)

        response = db.execute(text(query), values)
        db.commit()

        data = response.mappings().first()
        print("UPDATE CANDIDATE: ", data)

        return data

    except Exception as e:
        print(f"Error in updateCandidate: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to update candidate.")

@candidatesRouter.get("/getSavedCandidates")
def getSavedCandidates(db: Session = Depends(get_db), authUser = Depends(authUser)):
    try:

        query = """
            SELECT * FROM candidates
            WHERE user_id = :user_id AND saved = true;
        """

        value = {"user_id": authUser["id"]}

        response = db.execute(text(query), value)

        data = response.mappings().all()

        return data

    except Exception as e:
        print(f"Error in getSavedCandidates: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to get saved candidates.") 