from fastapi import APIRouter, HTTPException, Depends, Header
from app.database.db import get_db
from sqlalchemy.orm import Session
from app.schemas import AuthUser
from sqlalchemy import text
import bcrypt
import jwt
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
import os

JWT_SECRET = os.getenv("JWT_SECRET")

authRouter = APIRouter(prefix="/auth", tags=["auth"])

@authRouter.post("/postPassword")
def postPassword (dataUser: AuthUser, db: Session = Depends(get_db)):
    try:

        email = dataUser.email
        password = dataUser.password
        new_password = False

        if len(password) < 8 or not password:
            raise HTTPException(status_code=400, detail="Invalid password.")
        if len(email) > 50 or not email:
            raise HTTPException(status_code=400, detail="Invalid email.")
        if type(new_password) != bool:
            raise HTTPException(status_code=400, detail="Invalid data.")

        query = """
            UPDATE users
            SET password = :password,
            new_password = :new_password
            WHERE email = :email
            RETURNING *;
        """

        encodePassword = password.encode()

        hashedPassword = bcrypt.hashpw(encodePassword, bcrypt.gensalt()).decode()

        values = {"email": email, "password": hashedPassword, "new_password": new_password}

        response = db.execute(text(query), values)
        db.commit()

        data = response.mappings().first()

        return data

    except Exception as e:
        print(f"Error in postPassword {str(e)}")
        raise HTTPException(status_code=400, detail="Invalid Password")

@authRouter.post("/login")
def login (dataUser: AuthUser, db: Session = Depends(get_db)):
    try:

        email = dataUser.email
        password = dataUser.password

        if not email or not password:
            raise HTTPException(status_code=400, detail="Invalid data.")

        query = """
            SELECT * FROM users 
            WHERE email = :email;
        """

        value = {"email": email}

        response = db.execute(text(query), value)

        data = response.mappings().first()

        hashedPassword = data["password"]

        checkPasswords = bcrypt.checkpw(password.encode(), hashedPassword.encode())

        if not checkPasswords:
            raise HTTPException(status_code=400, detail="Incorrect Password.")

        expired = datetime.now(timezone.utc) + timedelta(hours=2)

        dataToken = {
            "id": data["id"],
            "name": data["name"],
            "last_name": data["last_name"],
            "email": data["email"],
            "password": data["password"],
            "new_password": data["new_password"],
            "exp": expired,
        }

        token = jwt.encode(
            dataToken,
            JWT_SECRET,
            algorithm="HS256"
        )

        return token

    except Exception as e:
        print(f"Error in login: {str(e)}")
        raise HTTPException(status_code=400, detail="Invalid Password.")

def authUser (authorization: str = Header()):
    try:

        token = authorization.removeprefix("Bearer ").strip()

        if not token:
            raise HTTPException(status_code=400, detail="Error auth user")

        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])

        return payload

    except jwt.ExpiredSignatureError:
        raise HTTPException(400, "Session closed.")
    except jwt.InvalidTOkenError:
        raise HTTPException(400, "Invalid Access.")
    except Exception as e:
        print("Error in authUser: ", str(e))
        raise HTTPException(status_code=400, detail="Error auth user")