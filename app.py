"""Route a sample enquiry and prepare a draft for a human to approve."""
import csv
import re
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from sklearn.feature_extraction.text import TfidfVectorizer

ROOT = Path(__file__).parent
with (ROOT / "examples.csv").open(encoding="utf8") as source:
    examples = list(csv.DictReader(source))

# Character fragments tolerate small spelling mistakes without a hosted model.
def normalize(text):
    return re.sub(r"\b(please|can|you|my|me|the|how|your|this|is|a|i|do|to|of|an)\b", " ", text.lower())


vectorizer = TfidfVectorizer(preprocessor=normalize, analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
matrix = vectorizer.fit_transform(row["message"] for row in examples)
drafts = {
    "sales": "Thanks for your interest. Which product, colour and quantity should we check for you?",
    "delivery": "Sorry for the uncertainty. Please share your order reference through our support channel so we can check the shipment.",
    "returns": "Sorry this did not work out. Please share your order reference and the issue so we can check the return or exchange options.",
}
signals = {
    "delivery": r"\b(track\w*|delivery|late|delayed|where is my order|courier)\b",
    "sales": r"\b(buy|purchase|price|quote|discount|stock|available|cost)\b",
    "returns": r"\b(return\w*|refund\w*|exchange|damaged|broken|replace\w*)\b",
}


def route(text: str) -> dict:
    similarities = (matrix @ vectorizer.transform([text]).T).toarray().ravel()
    scores = {q: max(float(s) for s, row in zip(similarities, examples)
                     if row["queue"] == q) for q in drafts}
    first, second, _ = sorted(scores, key=scores.get, reverse=True)
    hints = {q for q, pattern in signals.items() if re.search(pattern, text, re.I)}
    reason = "matched"
    if len(hints) > 1:
        reason = "multiple_requests"
    elif scores[first] < 0.32:
        reason = "weak_match"
    elif scores[first] - scores[second] < 0.10 or (hints and first not in hints):
        reason = "ambiguous"
    elif re.search(r"\b(not|never|don't|do not|no)\b", text, re.I) and first != "delivery":
        reason = "check_negation"
    queue = first if reason == "matched" else "human_review"
    return {"queue": queue, "reason": reason, "draft": drafts.get(queue),
            "similarity": {k: round(v, 3) for k, v in scores.items()},
            "requires_approval": True}


class Enquiry(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    message: str = Field(min_length=1, max_length=1000)


app = FastAPI(title="Customer enquiry routing")


@app.post("/enquiries")
def handle(enquiry: Enquiry):
    return route(enquiry.message)


@app.get("/", include_in_schema=False)
def demo():
    return FileResponse(ROOT / "index.html")

# Standalone web assets
@app.get("/project.css", include_in_schema=False)
def styles():
    return FileResponse(Path(__file__).with_name("project.css"))


@app.get("/project.js", include_in_schema=False)
def script():
    return FileResponse(Path(__file__).with_name("project.js"))


@app.get("/workflow.json", include_in_schema=False)
def workflow_download():
    return FileResponse(Path(__file__).with_name("workflow.json"))
