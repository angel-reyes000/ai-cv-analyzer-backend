from fastapi import APIRouter, Depends, HTTPException
from app.database.db import get_db
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.routers.auth import authUser

statusRouter = APIRouter(prefix="/status", tags=["status"])

@statusRouter.get("/getStatus")
def getStatus(db: Session = Depends(get_db), authUser = Depends(authUser)):
    try:

        query = """
            SELECT * FROM status
        """

        response = db.execute(text(query))

        data = response.mappings().all()

        return data

    except Exception as e:
        print(f"Error in getStatus: {str(e)}")
        raise HTTPException(status_code=400, detail="Error to get status.")