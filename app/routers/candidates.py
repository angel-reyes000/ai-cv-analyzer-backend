from sqlalchemy.orm import Session
from sqlalchemy import text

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
            "technical_skills": candidate["technical_skills"],
            "certifications": candidate["certifications"],
            "languages": candidate["languages"],
            "specific_knowledges": candidate["specific_knowledges"],
            "location": candidate["location"],
            "user_id": candidate["user_id"],
        }

        db.execute(text(query), values)