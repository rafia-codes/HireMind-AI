"""Small smoke evaluation with manually labelled relevant job IDs."""
from sqlalchemy import select
from backend.database import Base, engine, SessionLocal
from backend.models import Job
from backend.services.search import recommend_jobs

Base.metadata.create_all(bind=engine)
# Example query and hand-labelled relevant job IDs from the seeded demo dataset.
CASES = [
    {"query": "Python API backend role using FastAPI and SQL", "relevant_titles": {"Python Backend Intern", "Junior Backend Developer"}},
    {"query": "React frontend user interface developer", "relevant_titles": {"Frontend React Developer", "Full Stack Developer"}},
]

def main():
    with SessionLocal() as db:
        jobs = db.scalars(select(Job)).all()
        if not jobs:
            print("No jobs found. Start the app once to seed demo jobs, then run this script.")
            return
        precisions = []
        for case in CASES:
            results = recommend_jobs(case["query"], jobs)[:3]
            found = {r["job"]["title"] for r in results}
            hits = len(found & case["relevant_titles"])
            precision = hits / max(len(results), 1)
            precisions.append(precision)
            print(f'Query: {case["query"]}')
            print("Top results:", [r["job"]["title"] for r in results])
            print(f"Precision@3: {precision:.2f}\n")
        print(f"Mean Precision@3: {sum(precisions)/len(precisions):.2f}")
        print("Note: tiny hand-labelled smoke test, not a robust benchmark.")

if __name__ == "__main__":
    main()
