from fastapi import APIRouter, HTTPException, Depends, Query
from app.database.db import get_db
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Annotated

usersRouter = APIRouter(prefix="/users", tags=["users"])

@usersRouter.get("/getUser")
def getUsers(email: Annotated[str, Query(min_length=1, max_length=50)], db: Session = Depends(get_db)):
    try:

        query = "SELECT email, new_password FROM users WHERE email = :email;"

        value = {"email": email}

        response = db.execute(text(query), value)

        data = response.mappings().first()

        return data

    except Exception as e:
        print(f"Error in getUsers: {str(e)}")
        raise HTTPException(status_code=400, detail="Not found users")