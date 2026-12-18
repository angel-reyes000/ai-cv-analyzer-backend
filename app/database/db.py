from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException
from dotenv import load_dotenv
import os

load_dotenv()

DB_USER=os.getenv("DB_USER")
DB_PASSWORD=os.getenv("DB_PASSWORD")
DB_HOST=os.getenv("DB_HOST")
DB_PORT=os.getenv("DB_PORT")
DB_NAME=os.getenv("DB_NAME")

engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

session = sessionmaker(bind=engine, expire_on_commit=False)

def get_db ():
    try:
        get_session = session()
        print("Runnig session. ✅")
        yield get_session
    except HTTPException:
        # Errores propios de los endpoints (validaciones, 404...): se respetan su status y mensaje.
        raise
    except Exception as e:
        print("Error in db_connection: ", str(e))
        raise HTTPException(status_code=400, detail="Error connection to database")
    finally:
        get_session.close()