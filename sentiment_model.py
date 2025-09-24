import os
from typing import List, Dict, Any, Optional
from datetime import datetime

from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import torch

from nlp_pipeline import NLPPipeline
from models.db_models import Emotion

# List of supported emotion labels (Korean)
EMOTION_LABELS = [
    '신뢰',  # Trust
    '불안',  # Anxiety
    '기대',  # Expectation
    '만족',  # Satisfaction
    '분노',  # Anger
    '슬픔',  # Sadness
    '기쁨',  # Joy
    '혐오',  # Disgust
    '놀람',  # Surprise
    '중립'   # Neutral
]

class SentimentModel:
    """
    Multi-label sentiment/emotion classifier for Korean news/social text.
    Loads a transformer-based model and provides inference for fine-grained emotions.
    """
    def __init__(self, model_name_or_path: str = None, device: Optional[str] = None):
        self.model_name_or_path = model_name_or_path or os.getenv("SENTIMENT_MODEL_PATH", "beomi/KcELECTRA-base")
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name_or_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_name_or_path, num_labels=len(EMOTION_LABELS), problem_type="multi_label_classification"
        )
        self.model.to(self.device)
        self.pipeline = pipeline(
            "text-classification",
            model=self.model,
            tokenizer=self.tokenizer,
            device=0 if self.device == "cuda" else -1,
            return_all_scores=True
        )
        self.nlp_pipeline = NLPPipeline()
        self.emotion_label_to_id = {label: idx for idx, label in enumerate(EMOTION_LABELS)}

    def analyze(self, text: str, stakeholders: List[str], company: str, article_id: int) -> List[Dict[str, Any]]:
        """
        Analyze text and return multi-label emotion scores per stakeholder.
        Returns a list of dicts: [{emotion_label, score, stakeholder, company, article_id, timestamp}, ...]
        """
        # Preprocess text
        processed = self.nlp_pipeline.preprocess(text)
        # Model expects a list of texts
        results = self.pipeline(processed)
        # results: [[{'label': 'LABEL_0', 'score': 0.1}, ...]]
        if isinstance(results, list) and isinstance(results[0], list):
            scores = results[0]
        else:
            scores = results
        # Map model output to emotion labels
        emotion_scores = {}
        for idx, label in enumerate(EMOTION_LABELS):
            # Find corresponding label in model output
            label_key = f"LABEL_{idx}"
            score = next((item['score'] for item in scores if item['label'] == label_key), 0.0)
            emotion_scores[label] = score
        # Compose output per stakeholder
        now = datetime.utcnow()
        output = []
        for stakeholder in stakeholders:
            for label, score in emotion_scores.items():
                output.append({
                    "emotion_label": label,
                    "score": float(score),
                    "stakeholder": stakeholder,
                    "company": company,
                    "article_id": article_id,
                    "timestamp": now
                })
        return output

    def train(self, train_data_path: str, val_data_path: Optional[str] = None, epochs: int = 3):
        """
        Stub for training logic. In production, training is typically done offline.
        """
        raise NotImplementedError("Training is not supported in this deployment. Use a pre-trained model.")

    def get_emotion_id(self, session, label: str) -> Optional[int]:
        """
        Helper to get emotion_id from the Emotion table for DB insertion.
        """
        emotion = session.query(Emotion).filter_by(label=label).first()
        return emotion.id if emotion else None

# Example usage (for testing only)
if __name__ == "__main__":
    model = SentimentModel()
    text = "이 회사의 서비스는 매우 만족스럽고 신뢰가 갑니다."
    stakeholders = ["고객", "투자자"]
    company = "테스트회사"
    article_id = 1
    results = model.analyze(text, stakeholders, company, article_id)
    for r in results:
        print(r)
