from flask import Flask, render_template, request, jsonify
import pickle
import random
import re

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer


app = Flask(__name__)


# Load trained model
with open("chatbot_model.pkl", "rb") as f:
    model = pickle.load(f)


stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()


def preprocess(text):

    text = text.lower()

    text = re.sub(r"[^a-zA-Z\s]", "", text)

    words = text.split()

    words = [
        lemmatizer.lemmatize(word)
        for word in words
        if word not in stop_words
    ]

    return " ".join(words)


def generate_reply(category):

    replies = {

        "spam": [
            "This message appears to be spam. Please be careful with unknown links.",
            "The message has been classified as spam."
        ],

        "advertisement": [
            "This message appears to be an advertisement.",
            "This looks like promotional content."
        ],

        "urgent_reply": [
            "This message has been marked as urgent. Please respond as soon as possible.",
            "The message appears to require an immediate response."
        ],

        "moderate_reply": [
            "This message requires a response, but it does not appear to be urgent.",
            "The message has been marked as requiring a moderate-priority response."
        ],

        "normal": [
            "Thanks for your message!",
            "Hello! How can I help you?",
            "Nice to hear from you."
        ],

        "question": [
            "I detected a question in your message. Please provide more details.",
            "I'd be happy to help with your question."
        ],

        "complaint": [
            "I'm sorry to hear that. Your message has been identified as a complaint.",
            "I understand that you are reporting a problem. Please provide more details."
        ]
    }

    return random.choice(
        replies.get(
            category,
            ["Thank you for your message."]
        )
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()

    message = data.get("message", "").strip()

    if not message:
        return jsonify({
            "error": "Please enter a message."
        }), 400


    processed_message = preprocess(message)

    prediction = model.predict([processed_message])[0]

    probabilities = model.predict_proba([processed_message])[0]

    confidence = max(probabilities) * 100


    reply = generate_reply(prediction)


    return jsonify({

        "message": message,

        "category": prediction,

        "confidence": round(confidence, 2),

        "reply": reply

    })


if __name__ == "__main__":
    app.run(debug=True)