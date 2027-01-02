import io
import os

import anthropic
import pdfplumber
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from analysis import Analysis, analyze_with_claude, analyze_with_rules, find_skills
from auth_utils import get_current_user
from database import get_db
from matching import rank_companies

router = APIRouter(prefix="/resume", tags=["resume"])


class ResumeText(BaseModel):
    text: str = Field(min_length=20, max_length=20_000)


def analyze_pdf(file: UploadFile) -> Analysis:
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(status_code=503, detail="Claude analysis is not configured")
    try:
        with pdfplumber.open(io.BytesIO(file.file.read())) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:  # pdfplumber raises many unrelated types on a broken file
        raise HTTPException(status_code=422, detail="Could not read the PDF")
    if not text.strip():
        raise HTTPException(status_code=422, detail="Could not extract text from PDF")
    try:
        return analyze_with_claude(text)
    except (ValueError, anthropic.APIError):
        raise HTTPException(status_code=502, detail="Claude did not return a valid analysis")


@router.post("/preview")
def preview(resume: ResumeText, db: Session = Depends(get_db)):
    """Free rule-based analysis: no login, no paid API, the text is not stored."""
    analysis = analyze_with_rules(resume.text)
    return {
        "level": analysis.level,
        "skills": analysis.skills,
        "mentions": find_skills(resume.text),
        "matched_companies": [c for c in rank_companies(db, analysis.skills) if c["skill_match"]][:5],
    }


@router.post("/analyze", dependencies=[Depends(get_current_user)])
def analyze_resume(file: UploadFile = File(...)) -> Analysis:
    return analyze_pdf(file)


@router.post("/analyze-and-match", dependencies=[Depends(get_current_user)])
def analyze_and_match(file: UploadFile = File(...), db: Session = Depends(get_db)):
    analysis = analyze_pdf(file)
    return {"analysis": analysis, "matched_companies": rank_companies(db, analysis.skills)[:5]}
