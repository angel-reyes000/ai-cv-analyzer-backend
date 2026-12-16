from fastapi import APIRouter, HTTPException, Depends
from app.database.db import get_db
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.routers.auth import authUser

jobVacancyRouter = APIRouter(prefix="/jobVacancy", tags=["jobVacancy"])

@jobVacancyRouter.get("/getJobVacancies")
def getJobVacancies (db: Session = Depends(get_db), authUser =  Depends(authUser)):
    try:

        query = """
            SELECT * FROM job_vacancy
            WHERE user_id = :user_id
        """

        user_id = authUser["id"]

        value = {"user_id": user_id}

        print(value)

        response = db.execute(text(query), value)

        data = response.mappings().all()

        return data

    except Exception as e:
        print("Error in getJobVacancies: ", str(e))
        raise HTTPException(status_code=400, detail="Error to get job vacancies")