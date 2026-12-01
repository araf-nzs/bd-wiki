# Austian Wiki (Diarhost) - simplest version. No installs needed, only Python 3.
# Run:  python3 app.py     then open http://localhost:8000
import json, math, os, re
from http.server import BaseHTTPRequestHandler, HTTPServer

FOLDER = os.path.dirname(os.path.abspath(__file__))
STOP = set("a an the is are was were be do does did of in on at to for from by with and or but "
           "what which who when where why how this that it i you me my your tell give please about".split())


def words(text):
    # lowercase words, no stop words, "courses" -> "course"
    out = []
    for w in re.findall(r"\w+", text.lower()):
        if w not in STOP:
            out.append(w[:-1] if len(w) > 3 and w.endswith("s") else w)
    return out


def load_sentences():
    # re-read data.txt every question, so edits work without restarting
    path = os.path.join(FOLDER, "data.txt")
    if not os.path.exists(path):
        return []
    text = open(path, encoding="utf-8").read()
    sentences = []
    for block in re.split(r"\n\s*\n", text):
        block = re.sub(r"^\s*\d+\.\s*", "", block.strip())      # remove "1. " numbering
        block = re.sub(r"^[^.:]{1,60}:\s+", "", block)           # remove "Title:" heading
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"])", block):  # split into sentences
            if s.strip():
                sentences.append(s.strip())
    return sentences


def answer(question):
    if re.match(r"\s*(hi|hello|hey|salam)\b", question, re.I):
        return "Hello! I'm Austian Wiki. Ask me anything about my data."
    sentences = load_sentences()
    if not sentences:
        return "I can't find data.txt. Put it in the same folder as app.py."

    q = set(words(question))
    docs = [set(words(s)) for s in sentences]
    best, best_score = None, 0
    for sentence, d in zip(sentences, docs):
        score = 0
        for w in q & d:
            df = sum(1 for x in docs if w in x)          # rare words count more
            score += math.log(1 + len(docs) / df)
        if score > best_score:
            best, best_score = sentence, score
    if best_score < 1:
        return "Sorry, I couldn't find that in my data."
    return best


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        page = open(os.path.join(FOLDER, "index.html"), "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        question = json.loads(self.rfile.read(size))["question"]
        reply = json.dumps({"reply": answer(question)}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(reply)


print("Austian Wiki running at http://localhost:8000  (Ctrl+C to stop)")
HTTPServer(("", 8000), Handler).serve_forever()
