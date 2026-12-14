from fastapi import FastAPI
from app.routers.users import usersRouter
from fastapi.middleware.cors import CORSMiddleware
from app.routers.auth import authRouter
from dotenv import load_dotenv
import os

load_dotenv

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_CONNECTION")],
    allow_headers=["*"],
    allow_methods=["*"],
)

#Users
app.include_router(usersRouter)

#Auth
app.include_router(authRouter)

    

