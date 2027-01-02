import re
from sqlalchemy.orm import Session
from models.company import CompanyDB
from models.review import ReviewDB


def count_matches(skills: list[str], tech_stack: str | None) -> int:
    """Сколько навыков встречается в стеке целым словом: java != javascript, c != c++."""
    stack = (tech_stack or "").lower()
    unique = {s.strip().lower() for s in skills if s.strip()}
    return sum(
        1 for skill in unique
        if re.search(rf"(?<![\w+#]){re.escape(skill)}(?![\w+#])", stack)
    )


def rank_companies(db: Session, skills: list[str]) -> list[dict]:
    results = []
    for company in db.query(CompanyDB).all():
        reviews = db.query(ReviewDB).filter(ReviewDB.company_id == company.id).all()
        avg_rating = round(sum(r.rating for r in reviews) / len(reviews), 1) if reviews else 0
        score = count_matches(skills, company.tech_stack)

        if score > 0 or avg_rating > 0:
            results.append({
                "id": company.id,
                "name": company.name,
                "industry": company.industry,
                "tech_stack": company.tech_stack,
                "avg_rating": avg_rating,
                "review_count": len(reviews),
                "skill_match": score,
            })

    results.sort(key=lambda x: (x["skill_match"], x["avg_rating"]), reverse=True)
    return results
