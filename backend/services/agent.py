"""Small tool-using assistant. If OPENAI_API_KEY is absent, uses a transparent
retrieval-based fallback instead of pretending an LLM was called."""
import os
from .search import recommend_jobs

def answer_with_agent(message, candidate, jobs, history):
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            tools = [{
                "type": "function",
                "function": {
                    "name": "search_jobs",
                    "description": "Search and rank jobs for the saved candidate profile",
                    "parameters": {"type": "object", "properties": {
                        "location": {"type": "string"},
                        "role_hint": {"type": "string"}
                    }, "required": ["location", "role_hint"], "additionalProperties": False}
                }
            }]
            system = (
                "You are HireMind, a job-search assistant. Use search_jobs for job requests. "
                "Do not invent jobs. Explain matches using returned job data. "
                "Candidate profile: " + str(candidate.to_dict())
            )
            messages = [{"role": "system", "content": system}]
            for item in history[-6:]:
                messages.append({"role": item.role, "content": item.content})
            response = client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=messages, tools=tools, tool_choice="auto"
            )
            msg = response.choices[0].message
            if msg.tool_calls:
                import json
                args = json.loads(msg.tool_calls[0].function.arguments)
                profile = (f"{candidate.skills} {candidate.experience} "
                           f"{candidate.preferred_role} {candidate.interests} "
                           f"{args.get('role_hint','')} {args.get('location','')}")
                results = recommend_jobs(profile, jobs, args.get("location", ""))
                tool_result = json.dumps(results)
                final = client.chat.completions.create(
                    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                    messages=messages + [
                        {"role": "assistant", "content": None, "tool_calls": [t.model_dump() for t in msg.tool_calls]},
                        {"role": "tool", "tool_call_id": msg.tool_calls[0].id, "content": tool_result}
                    ]
                )
                return {"answer": final.choices[0].message.content or "Here are your matching jobs.",
                        "used_llm": True, "tool_used": "search_jobs", "results": results}
            return {"answer": msg.content or "Tell me what kind of job you want to find.",
                    "used_llm": True, "tool_used": None, "results": []}
        except Exception as exc:
            return {"answer": f"LLM integration error: {type(exc).__name__}. The semantic search API remains available.",
                    "used_llm": False, "tool_used": None, "results": []}

    profile = f"{candidate.skills} {candidate.experience} {candidate.preferred_role} {candidate.interests} {message}"
    results = recommend_jobs(profile, jobs, candidate.location)
    titles = [r["job"]["title"] for r in results[:3]]
    answer = ("I found these relevant roles using semantic matching: " + ", ".join(titles)
              if titles else "I could not find matching roles yet. Try adding more jobs.")
    return {"answer": answer, "used_llm": False, "tool_used": "local_semantic_search_fallback",
            "results": results[:5]}
