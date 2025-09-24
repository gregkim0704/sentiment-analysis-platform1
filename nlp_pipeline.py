import spacy
import nltk
from nltk.corpus import stopwords
from collections import Counter
import re
from typing import List, Dict, Any, Optional

# Load spaCy Korean model (ensure it's downloaded: ko_core_news_lg)
try:
    nlp = spacy.load("ko_core_news_lg")
except Exception as e:
    nlp = None
    print("spaCy Korean model not loaded. Please run: python -m spacy download ko_core_news_lg")

# Download NLTK stopwords if not already present
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

KOR_STOPWORDS = set(stopwords.words('korean')) if 'korean' in stopwords.fileids() else set()

# Example mapping for stakeholder keywords (should be expanded/configurable)
STAKEHOLDER_KEYWORDS = {
    '정부': ['정부', '행정', '관청', '정책'],
    '투자자': ['투자자', '주주', '펀드', '금융'],
    '고객': ['고객', '소비자', '이용자'],
    '직원': ['직원', '근로자', '노동자', '사원'],
    '경영진': ['경영진', '임원', 'CEO', '대표'],
    '협력사': ['협력사', '파트너', '공급업체'],
    '언론': ['언론', '기자', '매체'],
}

class NLPPipeline:
    def __init__(self):
        self.nlp = nlp
        self.stopwords = KOR_STOPWORDS
        self.stakeholder_keywords = STAKEHOLDER_KEYWORDS

    def preprocess(self, text: str) -> str:
        # Basic cleaning: remove special chars, normalize whitespace
        text = re.sub(r"[\r\n\t]+", " ", text)
        text = re.sub(r"[^\w\s가-힣]", "", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def tokenize(self, text: str) -> List[str]:
        # Use spaCy for tokenization
        if self.nlp:
            doc = self.nlp(text)
            tokens = [token.text for token in doc if not token.is_punct and not token.is_space]
        else:
            tokens = text.split()
        return tokens

    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        if self.stopwords:
            return [t for t in tokens if t not in self.stopwords]
        return tokens

    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        entities = []
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                entities.append({
                    'text': ent.text,
                    'label': ent.label_,
                    'start_char': ent.start_char,
                    'end_char': ent.end_char
                })
        return entities

    def extract_keywords(self, tokens: List[str], top_n: int = 10) -> List[str]:
        # Simple frequency-based keyword extraction
        freq = Counter(tokens)
        keywords = [word for word, count in freq.most_common(top_n)]
        return keywords

    def map_stakeholders(self, text: str) -> List[str]:
        found = set()
        for stakeholder, keywords in self.stakeholder_keywords.items():
            for kw in keywords:
                if kw in text:
                    found.add(stakeholder)
        return list(found)

    def analyze(self, text: str) -> Dict[str, Any]:
        cleaned = self.preprocess(text)
        tokens = self.tokenize(cleaned)
        tokens_wo_stop = self.remove_stopwords(tokens)
        entities = self.extract_entities(cleaned)
        keywords = self.extract_keywords(tokens_wo_stop)
        stakeholders = self.map_stakeholders(cleaned)
        return {
            'cleaned_text': cleaned,
            'tokens': tokens_wo_stop,
            'entities': entities,
            'keywords': keywords,
            'stakeholders': stakeholders
        }

# Example usage (for testing, remove in production)
if __name__ == "__main__":
    pipeline = NLPPipeline()
    sample_text = "삼성전자는 최근 정부의 정책 변화에 따라 투자자와 고객의 신뢰를 얻기 위해 새로운 전략을 발표했다."
    result = pipeline.analyze(sample_text)
    from pprint import pprint
    pprint(result)
