from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import EmailStr
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Field, Session, SQLModel, select

from database import engine


# -----------------------------
# DATABASE MODEL
# -----------------------------

class LeadBase(SQLModel):
    name: str = Field(min_length=2, max_length=100)
    # Keep the persisted column as str; validate format in the request schemas.
    email: str = Field(max_length=320)
    service_requested: str = Field(min_length=2, max_length=160)
    budget: float | None = Field(default=None, ge=0)


class Lead(LeadBase, table=True):
    __tablename__ = "leads"

    id: int | None = Field(default=None, primary_key=True)


# -----------------------------
# REQUEST SCHEMAS
# -----------------------------

class LeadCreate(SQLModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    service_requested: str = Field(min_length=2, max_length=160)
    budget: float | None = Field(default=None, ge=0)


class LeadUpdate(SQLModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    service_requested: str | None = Field(default=None, min_length=2, max_length=160)
    budget: float | None = Field(default=None, ge=0)


# -----------------------------
# APPLICATION LIFECYCLE
# -----------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    # create_all keeps first-time local setup simple for this portfolio demo.
    # A production deployment should use versioned Alembic migrations.
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(
    title="CENDARA Leads API",
    description=(
        "A REST API for managing business leads with validated requests, "
        "PostgreSQL persistence, pagination, and interactive API documentation."
    ),
    version="1.1.0",
    lifespan=lifespan,
)


# -----------------------------
# DATABASE SESSION
# -----------------------------

def get_session():
    with Session(engine) as session:
        yield session


# -----------------------------
# ROOT AND HEALTH CHECK
# -----------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to CENDARA Leads API",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health_check(session: Session = Depends(get_session)):
    """Report healthy only when the database can execute a simple query."""
    try:
        session.exec(text("SELECT 1")).one()
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        ) from None

    return {
        "status": "healthy",
        "database": "connected",
    }


# -----------------------------
# CREATE A LEAD
# -----------------------------

@app.post("/leads", response_model=Lead, status_code=201)
def create_lead(
    lead: LeadCreate,
    session: Session = Depends(get_session),
):
    new_lead = Lead(**lead.model_dump())

    session.add(new_lead)
    session.commit()
    session.refresh(new_lead)

    return new_lead


# -----------------------------
# RETRIEVE LEADS
# -----------------------------

@app.get("/leads", response_model=list[Lead])
def get_leads(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    session: Session = Depends(get_session),
):
    statement = select(Lead).order_by(Lead.id).offset(offset).limit(limit)
    return session.exec(statement).all()


@app.get("/leads/{lead_id}", response_model=Lead)
def get_lead(
    lead_id: int,
    session: Session = Depends(get_session),
):
    lead = session.get(Lead, lead_id)

    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")

    return lead


# -----------------------------
# UPDATE A LEAD
# -----------------------------

@app.patch("/leads/{lead_id}", response_model=Lead)
def update_lead(
    lead_id: int,
    lead_update: LeadUpdate,
    session: Session = Depends(get_session),
):
    lead = session.get(Lead, lead_id)

    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")

    updates = lead_update.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=422,
            detail="Provide at least one field to update",
        )

    for key, value in updates.items():
        if value is None and key != "budget":
            raise HTTPException(
                status_code=422,
                detail=f"{key} cannot be null",
            )
        setattr(lead, key, value)

    session.add(lead)
    session.commit()
    session.refresh(lead)

    return lead


# -----------------------------
# DELETE A LEAD
# -----------------------------

@app.delete("/leads/{lead_id}")
def delete_lead(
    lead_id: int,
    session: Session = Depends(get_session),
):
    lead = session.get(Lead, lead_id)

    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")

    deleted_lead = {
        "id": lead.id,
        "name": lead.name,
        "email": lead.email,
        "service_requested": lead.service_requested,
        "budget": lead.budget,
    }

    session.delete(lead)
    session.commit()

    return {
        "message": "Lead deleted successfully",
        "lead": deleted_lead,
    }
