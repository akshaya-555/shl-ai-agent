from app.retriever import retrieve


# ---------------- STATE ----------------
def build_state(messages):
    state = {
        "role": None,
        "seniority": None,
        "skills": set(),
        "refinements": []
    }

    for msg in messages:
        text = msg.content.lower()

        if "java" in text:
            state["role"] = "java developer"

        if "python" in text:
            state["role"] = "python developer"

        if "senior" in text:
            state["seniority"] = "senior"
        elif "mid" in text:
            state["seniority"] = "mid"
        elif "entry" in text:
            state["seniority"] = "entry"

        if "stakeholder" in text or "communication" in text:
            state["skills"].add("communication")

        if "personality" in text:
            state["skills"].add("personality")

        if "add" in text or "include" in text:
            state["refinements"].append(text)

    return state


# ---------------- INTENT ----------------
def classify_intent(state):
    if not state["role"]:
        return "clarify_role"

    if not state["seniority"]:
        return "clarify_seniority"

    return "recommend"


# ---------------- CLARIFY ----------------
def ask_clarification(state):
    if not state["role"]:
        return {
            "reply": "What role are you hiring for?",
            "recommendations": [],
            "end_of_conversation": False
        }

    return {
        "reply": "What is the seniority level (entry, mid, senior)?",
        "recommendations": [],
        "end_of_conversation": False
    }


# ---------------- COMPARISON ----------------
def compare_assessments(text):
    t = text.lower()

    if "opq" in t and "gsa" in t:
        return {
            "reply": "OPQ32r measures workplace personality traits, while GSA evaluates general cognitive ability and problem-solving skills.",
            "recommendations": [],
            "end_of_conversation": True
        }

    return None


# ---------------- DIVERSITY ----------------
def enforce_diversity(results):
    tech = None
    personality = None
    other = None

    for r in results:
        if r.get("type") == "K" and not tech:
            tech = r
        elif r.get("type") == "P" and not personality:
            personality = r
        else:
            if not other:
                other = r

    final = []
    if tech:
        final.append(tech)
    if personality:
        final.append(personality)
    if other:
        final.append(other)

    return final


# ---------------- FORMAT ----------------
def format_response(state, results):
    recs = []

    for r in results[:7]:
        recs.append({
            "name": r.get("name"),
            "url": r.get("url"),
            "test_type": r.get("type", "K")
        })

    return {
        "reply": f"Here are {len(recs)} SHL assessments for a {state['seniority']} {state['role']}.",
        "recommendations": recs,
        "end_of_conversation": False
    }


# ---------------- MAIN HANDLER ----------------
def handle_chat(messages):

    state = build_state(messages)

    last_user = messages[-1].content

    cmp = compare_assessments(last_user)
    if cmp:
        return cmp

    intent = classify_intent(state)

    if intent.startswith("clarify"):
        return ask_clarification(state)

    query = f"{state['role']} {state['seniority']} {' '.join(state['skills'])} {' '.join(state['refinements'])}"

    results = retrieve(query)
    results = enforce_diversity(results)

    return format_response(state, results)