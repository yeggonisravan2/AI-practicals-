import nltk
import pickle
import re

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

nltk.download("stopwords")
nltk.download("wordnet")

stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()


# Training dataset
data = [
    # Spam
    ("You won a lottery of $100000, click this link now", "spam"),
    ("Congratulations! You are selected for a free prize", "spam"),
    ("Claim your free reward immediately", "spam"),
    ("You have won a lucky draw", "spam"),

    # Advertisement
    ("Buy our new product today with 50 percent discount", "advertisement"),
    ("Limited time offer, shop now and save money", "advertisement"),
    ("Get premium membership at a special price", "advertisement"),
    ("Sale starts today, huge discounts available", "advertisement"),

    # Urgent Reply
    ("Please reply immediately, this is very urgent", "urgent_reply"),
    ("Emergency! I need your response right now", "urgent_reply"),
    ("This issue needs an immediate response", "urgent_reply"),
    ("Please respond as soon as possible", "urgent_reply"),

    # Moderate Reply
    ("Please reply when you get some time", "moderate_reply"),
    ("I would like an update on this issue", "moderate_reply"),
    ("Can you please respond to my request", "moderate_reply"),
    ("Please let me know when you are available", "moderate_reply"),

    # Normal
    ("Hello, how are you?", "normal"),
    ("Good morning, hope you are doing well", "normal"),
    ("Nice to meet you", "normal"),
    ("Thank you for your help", "normal"),

    # Question
    ("What is the status of my application?", "question"),
    ("Can you explain this problem?", "question"),
    ("How can I reset my password?", "question"),
    ("Where can I find the report?", "question"),

    # Complaint
    ("I am not satisfied with your service", "complaint"),
    ("My order has not arrived yet", "complaint"),
    ("The product I received is damaged", "complaint"),
    ("I want to report a problem", "complaint"),
]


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


texts = [preprocess(x[0]) for x in data]
labels = [x[1] for x in data]


model = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=5000
    )),
    ("classifier", MultinomialNB())
])


model.fit(texts, labels)


with open("chatbot_model.pkl", "wb") as f:
    pickle.dump(model, f)


print("Model trained successfully!")
print("Classes:", sorted(set(labels)))