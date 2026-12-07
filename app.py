from pathlib import Path
from flask import Flask, jsonify, request
import joblib
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from rag import answer_question, build_rag
from alerts import save_alert

app =Flask(__name__)
PROJECT_DIR=Path(__file__).resolve().parent

# load classifier and sentiment analyzer
model=joblib.load(PROJECT_DIR / "models" / "ticket_classifier.pkl")
analyzer=SentimentIntensityAnalyzer()

# initialize RAG only when /assist is first called
rag_components=None

# sentiment score
def get_sentiment(text):
    score=analyzer.polarity_scores(text)["compound"]
    if score>=0.05:
        return "positive"
    elif score<=-0.05:
        return "negative"
    else:
        return "neutral"

# get priority of the user input
def get_priority(text, sentiment):
    text = text.lower()

    urgent_phrases = [
        "card is lost",
        "card was lost",
        "lost my card",
        "lost my credit card",
        "lost my debit card",
        "card is stolen","money is stolen",
        "card was stolen",
        "stolen card",
        "fraud",
        "unauthorized transaction",
        "unauthorised transaction",
        "emergency",
    ]

    # urgent banking issues are high priority regardless of sentiment
    if any(phrase in text for phrase in urgent_phrases):
        return "high"

    if sentiment == "negative":
        return "medium"

    return "low"

# classify ticket category, get sentiment, get priority
def classify_ticket(text):
    category=model.predict([text])[0]
    sentiment=get_sentiment(text)
    priority=get_priority(text, sentiment)

    return {"category": str(category),"sentiment": sentiment,"priority": priority,}

# user input- read text and validate, remove extra spaces
def get_request_text():

    data=request.get_json(silent=True)
    if not isinstance(data, dict):
        return None

    text=data.get("text")
    if not isinstance(text, str) or not text.strip():
        return None

    return text.strip()

# category, sentiment, urgency classification endpoint
@app.route("/predict", methods=["POST"])
def predict():

    text=get_request_text()
    if text is None:
        return jsonify({"error": "Send a JSON object with a non-empty 'text' field."}), 400

    return jsonify(classify_ticket(text))

# faq retrieval using RAG + Ollama response endpoint
@app.route("/assist", methods=["POST"])
def assist():

    global rag_components

    text=get_request_text()
    if text is None:
        return jsonify({"error": "Send a JSON object with a non-empty 'text' field."}), 400

    classification=classify_ticket(text)

    alert_created=False

    if classification["priority"]=="high" :
        save_alert(
            text=text,
            category=classification["category"],
            sentiment=classification["sentiment"],
            priority=classification["priority"],
        )
        alert_created = True

    try:
        if rag_components is None:
            print("Loading RAG components.")
            rag_components=build_rag()
            print("RAG components are ready.")

        vector_store, chain=rag_components

        rag_result=answer_question(text,vector_store,chain)

    except Exception:
        app.logger.exception("RAG request failed")
        return jsonify({"error": (
                "Could not generate a response. Check the Flask terminal "
                "for details and make sure Ollama is running."
            )}), 500

    return jsonify({**classification, **rag_result, "alert_created": alert_created})

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5000)