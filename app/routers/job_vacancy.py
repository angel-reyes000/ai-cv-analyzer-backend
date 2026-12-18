from fastapi import APIRouter, HTTPException, Depends, Path
from typing import Annotated
from app.database.db import get_db
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.routers.auth import authUser
from app.schemas import JobVacancy, UpdateJobVacancy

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

@jobVacancyRouter.post("/postJobVacancy")
def postJobVacancy (vacancy: JobVacancy, db: Session = Depends(get_db), authUser = Depends(authUser)):
    try:

        query = """
            INSERT INTO job_vacancy (
                title,
                area,
                work_arrangement,
                location,
                minimum_experience,
                education_level,
                required_skills,
                lenguages,
                description,
                user_id
            )
            VALUES (
                :title,
                :area,
                :work_arrangement,
                :location,
                :minimum_experience,
                :education_level,
                :required_skills,
                :lenguages,
                :description,
                :user_id
            )
            RETURNING *;
        """

        values = {**vacancy.model_dump(), "user_id": authUser["id"]}

        response = db.execute(text(query), values)
        db.commit()

        data = response.mappings().first()

        return data

    except Exception as e:
        db.rollback()
        print("Error in postJobVacancy: ", str(e))
        raise HTTPException(status_code=400, detail="Error to create job vacancy")

@jobVacancyRouter.put("/updateJobVacancy")
def updateJobVacancy (vacancy: UpdateJobVacancy, db: Session = Depends(get_db), authUser = Depends(authUser)):
    try:

        query = """
            UPDATE job_vacancy
            SET title = :title,
            area = :area,
            work_arrangement = :work_arrangement,
            location = :location,
            minimum_experience = :minimum_experience,
            education_level = :education_level,
            required_skills = :required_skills,
            lenguages = :lenguages,
            description = :description
            WHERE id = :id AND user_id = :user_id
            RETURNING *;
        """

        values = {**vacancy.model_dump(), "user_id": authUser["id"]}

        response = db.execute(text(query), values)
        data = response.mappings().first()

        if not data:
            db.rollback()
            raise HTTPException(status_code=404, detail="Job vacancy not found.")

        db.commit()

        return data

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print("Error in updateJobVacancy: ", str(e))
        raise HTTPException(status_code=400, detail="Error to update job vacancy")

@jobVacancyRouter.delete("/deleteJobVacancy/{id}")
def deleteJobVacancy (id: Annotated[int, Path(gt=0)], db: Session = Depends(get_db), authUser = Depends(authUser)):
    try:

        values = {"id": id, "user_id": authUser["id"]}

        vacancy = db.execute(text("SELECT id FROM job_vacancy WHERE id = :id AND user_id = :user_id"), values).first()

        if not vacancy:
            raise HTTPException(status_code=404, detail="Job vacancy not found.")

        # Los candidatos analizados con esta vacante se conservan, solo quedan sin vacante (FK job_vacancy_id).
        db.execute(text("UPDATE candidates SET job_vacancy_id = NULL WHERE job_vacancy_id = :id"), {"id": id})

        query = """
            DELETE FROM job_vacancy
            WHERE id = :id AND user_id = :user_id
            RETURNING id;
        """

        response = db.execute(text(query), values)
        db.commit()

        data = response.mappings().first()

        return data

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        print("Error in deleteJobVacancy: ", str(e))
        raise HTTPException(status_code=400, detail="Error to delete job vacancy")
