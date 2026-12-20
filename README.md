# Customer enquiry automation

**[Try the live browser demo](https://rithikjangid.github.io/automation-lab/routing.html)** · [Portfolio](https://rithikjangid.github.io/) · [Combined deployment source](https://github.com/rithikjangid/automation-lab)

No installation is required for the hosted demo. The browser downloads Python packages on first use. Use sample enquiries only; this demonstration does not send messages.

A customer asks about delivery and a refund in the same message. Sending a tracking reply alone would miss half the request. This local triage tool routes mixed requests to a person and prepares a draft for clear enquiries. It sends no messages.

![Latest browser demo](https://raw.githubusercontent.com/rithikjangid/automation-lab/portfolio-previews/captures/routing.jpg)

## How it works

1. Fit a TF-IDF model on 24 labelled English examples in [examples.csv](examples.csv). Common filler words are removed. Short character sequences capture related spellings.
2. Compare a new message to each training example using cosine similarity. The nearest example in each queue sets its score.
3. Require a top score of 0.32 or more and a lead of at least 0.10. Conflicting topic signals, weak matches and some negated requests go to human review.
4. Return a suggested queue and a fixed reply template. No customer data leaves the local application. The scores measure text overlap, not the probability that a reply is correct.

## Run it

Use Python 3.12. Open a terminal in the project folder. On Windows with PowerShell, run

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m unittest -v
.venv\Scripts\python.exe -m uvicorn app:app
```

On macOS or Linux, run

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python -m uvicorn app:app
```

Open [the demo](http://127.0.0.1:8000/) or [the API explorer](http://127.0.0.1:8000/docs). The browser form calls FastAPI directly. The optional n8n workflow provides another entry point for integrations.

Run the projects separately because each uses port 8000 by default.

## Try the API

Send a POST request to `/enquiries` with the following JSON.

```json
{"message":"Please track my order"}
```

The result includes `queue: delivery`, a draft asking for the order reference, per-queue scores and `requires_approval: true`. Try “I want to return this and buy another” to see a human review result with no draft.

To connect a local n8n instance, import [workflow.json](workflow.json), listen for a test event and POST the same JSON to the displayed webhook URL. The HTTP Request node assumes n8n and Python share a host. Only use fictitious input. n8n can store execution data.

## Testing and limits

The tests exercise 14 hand-written routing cases plus invalid input. These are development checks, not an estimate of real customer accuracy. The dataset is small and English-only. Sarcasm, unfamiliar topics and complex wording can lead to mistakes. This demo uses scikit-learn and templates. It has no live mailbox, approval system or LLM dependency.

## Practice

Compare “Please track my order” and “Please update my email address”. Inspect the scores. Add three new sales examples, restart the server, then check a different sales phrase and rerun the tests.


## Publishing updates

Edit `app.py` for Python, `index.html` for the page and its hero summary, and `project.js` or `project.css` for interactions and styling. Push to `main`. Automation Lab checks for changes every 30 minutes and refreshes the demo and portfolio after validation. Keep the standalone markers, API paths and demo selectors intact. New dependencies or files require a matching update to the lab importer. Documentation and tests stay in this repository.
