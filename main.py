
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import SQLModel, Field, Session, select

from database import engine


# -----------------------------
# DATABASE MODELS
# -----------------------------

class LeadBase(SQLModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    service_requested: str
    budget: float | None = None


# Actual PostgreSQL table
class Lead(LeadBase, table=True):
    __tablename__ = "leads"

    id: int | None = Field(default=None, primary_key=True)


# Data required when creating a lead
class LeadCreate(LeadBase):
    pass


# Data allowed when updating a lead
class LeadUpdate(SQLModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: str | None = None
    service_requested: str | None = None
    budget: float | None = None


# -----------------------------
# CREATE DATABASE TABLES
# -----------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(
    title="CENDARA Leads API",
    description="A REST API for managing business leads",
    version="1.0.0",
    lifespan=lifespan
)


# -----------------------------
# DATABASE SESSION
# -----------------------------

def get_session():
    with Session(engine) as session:
        yield session


# -----------------------------
# HOMEPAGE
# -----------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to CENDARA Leads API",
        "status": "running"
    }


# -----------------------------
# HEALTH CHECK
# -----------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# -----------------------------
# CREATE A LEAD
# -----------------------------

@app.post("/leads", status_code=201, response_model=Lead)
def create_lead(
    lead: LeadCreate,
    session: Session = Depends(get_session)
):

    new_lead = Lead(**lead.model_dump())

    session.add(new_lead)
    session.commit()
    session.refresh(new_lead)

    return new_lead


# -----------------------------
# RETRIEVE ALL LEADS
# -----------------------------

@app.get("/leads", response_model=list[Lead])
def get_leads(session: Session = Depends(get_session)):

    leads = session.exec(select(Lead)).all()

    return leads


# -----------------------------
# RETRIEVE ONE LEAD
# -----------------------------

@app.get("/leads/{lead_id}", response_model=Lead)
def get_lead(
    lead_id: int,
    session: Session = Depends(get_session)
):

    lead = session.get(Lead, lead_id)

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    return lead


# -----------------------------
# UPDATE A LEAD
# -----------------------------

@app.patch("/leads/{lead_id}", response_model=Lead)
def update_lead(
    lead_id: int,
    lead_update: LeadUpdate,
    session: Session = Depends(get_session)
):

    lead = session.get(Lead, lead_id)

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    updates = lead_update.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=422,
            detail="Provide at least one field to update"
        )

    for key, value in updates.items():

        if value is None and key != "budget":
            raise HTTPException(
                status_code=422,
                detail=f"{key} cannot be null"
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
    session: Session = Depends(get_session)
):

    lead = session.get(Lead, lead_id)

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found"
        )

    deleted_lead = {
        "id": lead.id,
        "name": lead.name,
        "email": lead.email,
        "service_requested": lead.service_requested,
        "budget": lead.budget
    }

    session.delete(lead)
    session.commit()

    return {
        "message": "Lead deleted successfully",
        "lead": deleted_lead
    }
