import json
import numpy as np
from .embeddings import embed_text

def recommend_jobs(profile, jobs, preferred_location=""):
    if not jobs:
        return []
    query_vector = np.array(embed_text(profile), dtype=float)
    scored = []
    for job in jobs:
        try:
            vector = np.array(json.loads(job.embedding), dtype=float)
            if vector.size != query_vector.size or not vector.size:
                score = 0.0
            else:
                denom = np.linalg.norm(query_vector) * np.linalg.norm(vector)
                score = float(np.dot(query_vector, vector) / denom) if denom else 0.0
        except Exception:
            score = 0.0
        location_bonus = 0.05 if preferred_location and preferred_location.lower() in job.location.lower() else 0.0
        scored.append((min(score + location_bonus, 1.0), job))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [{"job": job.to_dict(), "match_score": round(score * 100, 1),
             "reason": "Ranked using profile-to-job text similarity"
                       + (" and preferred-location match" if preferred_location and preferred_location.lower() in job.location.lower() else "")}
            for score, job in scored[:8]]
