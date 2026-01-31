import text2emotion as te
from .utils import logger

class EmotionAnalyzer:
    """
    Analyzes text to detect specific emotions: Happy, Angry, Sad, Surprise, Fear.
    """
    
    def analyze(self, text: str) -> dict:
        """
        Returns normalized emotion scores.
        """
        try:
            # text2emotion returns dictionary like {'Happy': 0.0, 'Angry': 0.0, ...}
            emotions = te.get_emotion(text)
            
            # Normalize to ensure all keys exist
            normalized = {
                'Happy': emotions.get('Happy', 0.0),
                'Angry': emotions.get('Angry', 0.0),
                'Sad': emotions.get('Sad', 0.0),
                'Surprise': emotions.get('Surprise', 0.0),
                'Fear': emotions.get('Fear', 0.0)
            }
            
            # Log dominant emotion
            dominant = max(normalized, key=normalized.get)
            if normalized[dominant] > 0:
                logger.info(f"Dominant emotion: {dominant} ({normalized[dominant]:.2f})")
            
            return normalized
            
        except Exception as e:
            logger.error(f"Emotion analysis failed: {e}")
            return {'Happy': 0, 'Angry': 0, 'Sad': 0, 'Surprise': 0, 'Fear': 0}
