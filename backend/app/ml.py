
import pickle
from pathlib import Path


# Locate trained ML model
MODEL_PATH = Path(__file__).resolve().parent / "signaldsk_model.pkl"


# Load model
with open(MODEL_PATH, "rb") as file:
    model = pickle.load(file)


def predict_issue(description: str):
    """
    Predict issue category and confidence score.
    """

    probabilities = model.predict_proba([description])[0]

    predicted_index = probabilities.argmax()

    category = model.classes_[predicted_index]

    confidence = float(probabilities[predicted_index])

    return {
        "category": category,
        "confidence": round(confidence, 4)
    }
