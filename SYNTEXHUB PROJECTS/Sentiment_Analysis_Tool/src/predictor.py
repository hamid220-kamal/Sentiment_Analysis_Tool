from .preprocessor import Preprocessor
from .feature_extractor import FeatureExtractor
from .model_trainer import ModelTrainer
from .emotion_analyzer import EmotionAnalyzer
from .entity_analyzer import EntityAnalyzer
from .reasoner import Reasoner  # NEW
from .config import MODEL_PATH, VECTORIZER_PATH
from .utils import logger
import numpy as np


class Predictor:
    """
    Handles inference for new text inputs with enhanced features (Sentiment + Emotion + Entities + Reasoning).
    """
    
    def __init__(self):
        self.preprocessor = Preprocessor()
        self.feature_extractor = FeatureExtractor()
        self.model_trainer = ModelTrainer()
        self.emotion_analyzer = EmotionAnalyzer()
        self.entity_analyzer = EntityAnalyzer()
        self.reasoner = Reasoner() # NEW
        self.is_loaded = False
    
    # ... (load_models and helper methods remain same) ...

    def predict_single(self, text: str, show_confidence: bool = True):
        # ... (Previous code) ...
        
        # Predict Sentiment
        prediction = self.model_trainer.predict(X)[0]
        
        result = {'sentiment': prediction}
        
        if show_confidence:
            # ... (Previous code) ...
            
            # Extract keywords
            pos_keywords, neg_keywords = self._extract_keywords(text, X)
            
            # ... (Previous code) ...
            
            # NEW: Analyze Emotion
            emotions = self.emotion_analyzer.analyze(text)
            
            # NEW: Analyze Entities
            entities = self.entity_analyzer.analyze(text, confidence if prediction == "positive" else 1-confidence)
            
            # Construct partial result for reasoner
            partial_result = {
                'sentiment': prediction,
                'confidence': confidence,
                'keywords': {'positive': pos_keywords, 'negative': neg_keywords},
                'emotions': emotions
            }
            
            # NEW: Generate Reasoning
            explanation = self.reasoner.explain(text, partial_result)
            
            result['confidence'] = confidence
            result['intensity'] = intensity
            result['probabilities'] = {
                'negative': proba[0],
                'positive': proba[1]
            }
            result['keywords'] = {
                'positive': pos_keywords,
                'negative': neg_keywords
            }
            result['emotions'] = emotions
            result['entities'] = entities
            result['reasoning'] = explanation # NEW
        
        return result

    
    def load_models(self, model_path=MODEL_PATH, vectorizer_path=VECTORIZER_PATH):
        """
        Loads trained model and vectorizer.
        """
        logger.info("Loading model artifacts...")
        self.model_trainer.load_model(model_path)
        self.feature_extractor.load_vectorizer(vectorizer_path)
        self.is_loaded = True
        logger.info("✓ All artifacts loaded successfully")
    
    def _extract_keywords(self, text: str, X, top_n: int = 5):
        """
        Extract top influential keywords from text.
        """
        # Get feature names
        feature_names = self.feature_extractor.get_feature_names()
        
        # Get feature importances (coefficients)
        if hasattr(self.model_trainer.model, 'coef_'):
            coef = self.model_trainer.model.coef_[0]
        else:
            # For GridSearchCV
            coef = self.model_trainer.model.best_estimator_.coef_[0]
        
        # Get non-zero features in this text
        feature_indices = X.nonzero()[1]
        
        if len(feature_indices) == 0:
            return [], []
        
        # Get words and their importance
        word_importance = []
        for idx in feature_indices:
            word = feature_names[idx]
            importance = coef[idx] * X[0, idx]
            word_importance.append((word, importance))
        
        # Sort by absolute importance
        word_importance.sort(key=lambda x: abs(x[1]), reverse=True)
        
        # Split into positive and negative
        positive_words = [w for w, imp in word_importance if imp > 0][:top_n]
        negative_words = [w for w, imp in word_importance if imp < 0][:top_n]
        
        return positive_words, negative_words
    
    def _calculate_intensity(self, confidence: float, sentiment: str):
        """
        Calculate sentiment intensity on 0-100 scale.
        """
        # Map to 0-100 where 50 is neutral
        if sentiment == "positive":
            intensity = 50 + (confidence * 50)
        else:
            intensity = 50 - (confidence * 50)
        
        return int(intensity)
    
    def predict_single(self, text: str, show_confidence: bool = True):
        """
        Predicts sentiment, emotion, and entities for a single text input.
        """
        if not self.is_loaded:
            raise ValueError("Models not loaded. Call load_models() first.")
        
        # Preprocess
        processed_text = self.preprocessor.preprocess(text)
        
        # Vectorize
        X = self.feature_extractor.transform([processed_text])
        
        # Predict Sentiment
        prediction = self.model_trainer.predict(X)[0]
        
        result = {'sentiment': prediction}
        
        if show_confidence:
            proba = self.model_trainer.predict_proba(X)[0]
            confidence = max(proba)
            
            # Extract keywords
            pos_keywords, neg_keywords = self._extract_keywords(text, X)
            
            # Calculate intensity
            intensity = self._calculate_intensity(confidence, prediction)
            
            # NEW: Analyze Emotion
            emotions = self.emotion_analyzer.analyze(text)
            
            # NEW: Analyze Entities
            entities = self.entity_analyzer.analyze(text, confidence if prediction == "positive" else 1-confidence)
            
            result['confidence'] = confidence
            result['intensity'] = intensity
            result['probabilities'] = {
                'negative': proba[0],
                'positive': proba[1]
            }
            result['keywords'] = {
                'positive': pos_keywords,
                'negative': neg_keywords
            }
            result['emotions'] = emotions
            result['entities'] = entities
        
        return result
    
    def predict_batch(self, texts: list):
        """
        Predicts sentiment for multiple texts.
        (Simplified: Batch mode skips emotion/entity for speed)
        """
        if not self.is_loaded:
            raise ValueError("Models not loaded. Call load_models() first.")
        
        logger.info(f"Predicting sentiment for {len(texts)} texts...")
        
        # Preprocess all
        processed = self.preprocessor.preprocess_batch(texts)
        
        # Vectorize
        X = self.feature_extractor.transform(processed)
        
        # Predict
        predictions = self.model_trainer.predict(X)
        probabilities = self.model_trainer.predict_proba(X)
        
        results = []
        for i, (pred, proba) in enumerate(zip(predictions, probabilities)):
            confidence = max(proba)
            
            # Extract keywords for each text
            X_single = X[i:i+1]
            pos_keywords, neg_keywords = self._extract_keywords(texts[i], X_single)
            
            # Calculate intensity
            intensity = self._calculate_intensity(confidence, pred)
            
            results.append({
                'text': texts[i],
                'sentiment': pred,
                'confidence': confidence,
                'intensity': intensity,
                'probabilities': {
                    'negative': proba[0],
                    'positive': proba[1]
                },
                'keywords': {
                    'positive': pos_keywords,
                    'negative': neg_keywords
                },
                # Skip emotion/entity for batch to maintain performance
                'emotions': {},
                'entities': []
            })
        
        return results
