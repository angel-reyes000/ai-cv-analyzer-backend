from fastapi import APIRouter, Depends, HTTPException
from app.database.db import get_db
from app.routers.auth import authUser
from sqlalchemy.orm import Session
from sqlalchemy import text
import json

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
                    languages, 
                    specific_knowledges, 
                    location, 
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
                    :languages, 
                    :specific_knowledges, 
                    :location, 
                    :user_id
                )
                RETURNING *;
            """

    for candidate in list_candidates:
        values = {
            "name": candidate["name"],
            "last_name": candidate["last_name"],
            "status": candidate["status"],
            "role": candidate["role"],
            "time_experience": candidate["time_experience"],
            "compability": candidate["compability"],
            "job_vacancy_id": candidate["job_vacancy_id"],
            "saved": candidate["saved"],
            "experience": json.dumps(candidate["experience"], ensure_ascii=False),
            "technical_skills": candidate["technical_skills"],
            "certifications": candidate["certifications"],
            "languages": candidate["languages"],
            "specific_knowledges": candidate["specific_knowledges"],
            "location": candidate["location"],
            "user_id": candidate["user_id"],
        }

        db.execute(text(query), values)