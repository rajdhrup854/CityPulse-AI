
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import Request
from pydantic import BaseModel, Field

import database
import ai_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    database.initialize_database()
    yield


app = FastAPI(
    title="CityPulse AI",
    description="AI-Powered Civic Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan
)

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


class ComplaintInput(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(default="", max_length=150)
    title: str = Field(min_length=5, max_length=200)
    description: str = Field(min_length=10, max_length=3000)
    location: str = Field(min_length=2, max_length=200)


class StatusInput(BaseModel):
    status: str


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.get("/admin", response_class=HTMLResponse)
async def admin(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={}
    )


@app.get("/api/health")
async def health():
    return {"status": "online", "application": "CityPulse AI"}


@app.post("/api/complaints")
async def submit_complaint(complaint: ComplaintInput):

    complaint_id = database.add_complaint(
        complaint.name,
        complaint.email,
        complaint.title,
        complaint.description,
        complaint.location
    )

    try:
        ai_result = ai_engine.analyze_complaint(
            complaint.title,
            complaint.description,
            complaint.location
        )

        database.update_ai_analysis(
            complaint_id,
            ai_result["category"],
            ai_result["severity"],
            ai_result["priority"],
            ai_result["analysis"]
        )

    except Exception as error:
        print("AI analysis failed:", error)
        ai_result = None

    saved_complaint = database.get_complaint(complaint_id)

    return {
        "message": "Complaint submitted successfully",
        "complaint_id": complaint_id,
        "complaint": saved_complaint,
        "ai_analysis": ai_result
    }


@app.get("/api/complaints")
async def get_complaints():
    return database.get_all_complaints()


@app.get("/api/complaints/{complaint_id}")
async def get_single_complaint(complaint_id: int):
    complaint = database.get_complaint(complaint_id)

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found"
        )

    return complaint


@app.patch("/api/complaints/{complaint_id}/status")
async def update_status(complaint_id: int, data: StatusInput):

    try:
        updated = database.update_complaint_status(
            complaint_id,
            data.status
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found"
        )

    return {
        "message": "Complaint status updated successfully",
        "complaint_id": complaint_id,
        "status": data.status
    }


@app.get("/api/dashboard")
async def dashboard():
    return database.get_dashboard_statistics()


@app.get("/api/ai-report")
async def ai_report():
    complaints = database.get_all_complaints()

    if not complaints:
        return {
            "report": "No complaints available for analysis."
        }

    try:
        report_data = ai_engine.generate_city_report(complaints)
        return report_data

    except Exception as error:
        print("Report generation failed:", error)
        raise HTTPException(
            status_code=503,
            detail="AI report generation is currently unavailable."
        )
