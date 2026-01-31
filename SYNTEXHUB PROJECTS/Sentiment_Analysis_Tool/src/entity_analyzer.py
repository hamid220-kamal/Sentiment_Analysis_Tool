import spacy
from .utils import logger

class EntityAnalyzer:
    """
    Extracts entities (People, Orgs, Locations) and resolves sentiment per entity.
    """
    
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("✓ SpaCy model loaded")
        except OSError:
            logger.warning("SpaCy model not found. Downloading...")
            from spacy.cli import download
            download("en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")
            
    def analyze(self, text: str, sentiment_score: float) -> dict:
        """
        Extracts entities and assigns contextual sentiment.
        """
        doc = self.nlp(text)
        
        entities = {
            "ORG": [],    # Companies, organizations
            "PERSON": [], # People
            "GPE": [],    # Countries, cities
            "PRODUCT": [] # Objects, vehicles, etc.
        }
        
        # Extract entities
        for ent in doc.ents:
            if ent.label_ in entities:
                entities[ent.label_].append(ent.text)
        
        # Simple heuristic: Assign overall sentiment to all entities for now
        # (Sophisticated aspect-based sentiment would require a heavier model)
        entity_sentiments = []
        for label, names in entities.items():
            for name in names:
                entity_sentiments.append({
                    "name": name,
                    "type": label,
                    "sentiment": "positive" if sentiment_score > 0.5 else "negative",
                    "score": sentiment_score
                })
                
        return entity_sentiments
