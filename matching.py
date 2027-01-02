import re
from sqlalchemy import func
from sqlalchemy.orm import Session
from models.company import CompanyDB
from models.review import ReviewDB


def matched_skills(skills: list[str], tech_stack: str | None) -> list[str]:
    """Skills found in the stack as whole words: java != javascript, c != c++."""
    stack = (tech_stack or "").lower()
    unique = {s.strip().lower(): s.strip() for s in skills if s.strip()}
    return [
        original for lowered, original in unique.items()
        if re.search(rf"(?<![\w+#]){re.escape(lowered)}(?![\w+#])", stack)
    ]


def companies_with_ratings(db: Session) -> list[dict]:
    rows = (
        db.query(CompanyDB, func.avg(ReviewDB.rating), func.count(ReviewDB.id))
        .outerjoin(ReviewDB, ReviewDB.company_id == CompanyDB.id)
        .group_by(CompanyDB.id)
        .order_by(CompanyDB.id)
    )
    return [
        {
            "id": company.id,
            "name": company.name,
            "industry": company.industry,
            "website": company.website,
            "tech_stack": company.tech_stack,
            "avg_rating": round(float(avg), 1) if avg is not None else 0,
            "review_count": count,
        }
        for company, avg, count in rows
    ]


def rank_companies(db: Session, skills: list[str]) -> list[dict]:
    results = []
    for company in companies_with_ratings(db):
        matched = matched_skills(skills, company["tech_stack"])
        if matched or company["avg_rating"] > 0:
            results.append({**company, "skill_match": len(matched), "matched_skills": matched})

    results.sort(key=lambda x: (x["skill_match"], x["avg_rating"]), reverse=True)
    return results
