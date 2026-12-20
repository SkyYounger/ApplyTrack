from typing import Annotated

import schemas
from database import get_db
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.exception_handlers import request_validation_exception_handler
from models import Application
from sqlalchemy.orm import Session
from models import Application, User
from security import hash_password, create_access_token
from sqlalchemy.exc import IntegrityError
from auth import authenticate_user, get_current_user

DBSession = Annotated[Session, Depends(get_db)]

CurrentUser = Annotated[User, Depends(get_current_user)]

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/applications")
def get_applications(db: DBSession):
    return db.query(Application).all()


# Getting a specific application
@app.get("/applications/{application_id}")
def get_application(application_id: int, db: DBSession):

    application = db.query(Application).filter(Application.id == application_id).first()

    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")

    return application


@app.post("/applications")
def create_application(application: schemas.ApplicationCreate, db: DBSession):

    new_application = Application(
        company=application.company,
        job_title=application.job_title,
        status=application.status,
        salary=application.salary,
        location=application.location,
        date_applied=application.date_applied,
        job_link=application.job_link,
        notes=application.notes,
        interview_date=application.interview_date,
        follow_up_date=application.follow_up_date,
        follow_up_completed=application.follow_up_completed,
    )

    db.add(new_application)
    db.commit()
    db.refresh(new_application)

    return new_application


@app.post("/auth/register", response_model=schemas.UserResponse, status_code=201)
def register_user(user: schemas.UserCreate, db: DBSession):
    email = user.email.lower()

    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Email already registered")
    new_user = User(
        email=email,
        hashed_password=hash_password(user.password),
    )

    db.add(new_user)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()

        if exc.orig.diag.constraint_name == "users_email_key":
            raise HTTPException(
                status_code=409, detail="Email already registered"
            ) from exc

        raise

    db.refresh(new_user)

    return new_user


@app.post("/auth/login", response_model=schemas.TokenResponse)
def login_user(user: schemas.UserLogin, db: DBSession):
    authentication_check = authenticate_user(user.email, user.password, db)

    if authentication_check is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(authentication_check.id)

    return {"access_token": token, "token_type": "bearer"}


@app.get("/auth/me", response_model=schemas.UserResponse)
def get_me(current_user: CurrentUser):
    return current_user


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    if request.url.path.startswith("/auth/"):
        return JSONResponse(
            status_code=422, content={"detail": "Invalid authentication input"}
        )

    return await request_validation_exception_handler(request, exc)


@app.delete("/applications/{application_id}")
def delete_application(application_id: int, db: DBSession):

    application = db.query(Application).filter(Application.id == application_id).first()

    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")

    db.delete(application)
    db.commit()

    return {"message": "Application deleted successfully"}


@app.put("/applications/{application_id}")
def update_application(
    application_id: int,
    updated_application: schemas.ApplicationCreate,
    db: DBSession,
):

    application = db.query(Application).filter(Application.id == application_id).first()

    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")

    application.company = updated_application.company
    application.job_title = updated_application.job_title
    application.status = updated_application.status
    application.salary = updated_application.salary
    application.location = updated_application.location
    application.date_applied = updated_application.date_applied
    application.job_link = updated_application.job_link
    application.notes = updated_application.notes
    application.interview_date = updated_application.interview_date
    application.follow_up_date = updated_application.follow_up_date
    application.follow_up_completed = updated_application.follow_up_completed

    db.commit()
    db.refresh(application)

    return application
