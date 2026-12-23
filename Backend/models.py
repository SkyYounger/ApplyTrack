from database import Base
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    func,
    true,
)


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", name="fk_applications_user_id"),
        nullable=False,
        index=True,
    )

    company = Column(String)
    job_title = Column(String)
    status = Column(String)
    salary = Column(String)
    location = Column(String)
    date_applied = Column(Date, nullable=True)
    interview_date = Column(Date, nullable=True)
    follow_up_date = Column(Date, nullable=True)
    follow_up_completed = Column(Boolean, default=False, nullable=False)
    job_link = Column(String)
    notes = Column(String)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    is_active = Column(Boolean, server_default=true(), nullable=False)
