
import pickle
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


# Training dataset
training_data = [
    ("Unable to login to my account", "Authentication"),
    ("Password reset is not working", "Authentication"),
    ("My account is locked", "Authentication"),
    ("Cannot access the dashboard", "Authentication"),

    ("Application crashes when I open it", "Application Bug"),
    ("The page displays an error", "Application Bug"),
    ("Button is not responding", "Application Bug"),
    ("Application freezes unexpectedly", "Application Bug"),

    ("Internet connection is very slow", "Network"),
    ("Unable to connect to the server", "Network"),
    ("Network connection keeps disconnecting", "Network"),
    ("VPN is not connecting", "Network"),

    ("Request access to software installation", "Service Request"),
    ("Need a new laptop for work", "Service Request"),
    ("Please install Python on my computer", "Service Request"),
    ("Request access to company software", "Service Request"),

    ("Email is not sending messages", "Email"),
    ("Unable to receive emails", "Email"),
    ("Outlook is not opening", "Email"),
    ("Email attachments are missing", "Email"),
]


texts = [item[0] for item in training_data]
labels = [item[1] for item in training_data]


# Create ML pipeline
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2)
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            random_state=42
        )
    )
])


# Train model
model.fit(texts, labels)


# Save trained model
MODEL_PATH = Path(__file__).resolve().parent / "signaldsk_model.pkl"

with open(MODEL_PATH, "wb") as file:
    pickle.dump(model, file)


print("SignalDesk ML model trained successfully!")
print(f"Model saved at: {MODEL_PATH}")
print(f"Training samples: {len(training_data)}")
print(f"Categories: {model.classes_}")
