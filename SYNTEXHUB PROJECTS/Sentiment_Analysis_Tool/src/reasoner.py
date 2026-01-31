from .utils import logger

class Reasoner:
    """
    Generates human-readable explanations for sentiment predictions.
    """
    
    def explain(self, text: str, analysis_result: dict) -> str:
        """
        Constructs a reasoning sentence based on analysis data.
        """
        sentiment = analysis_result['sentiment']
        confidence = analysis_result['confidence']
        keywords = analysis_result['keywords']
        emotions = analysis_result.get('emotions', {})
        
        reasons = []
        
        # 1. Intensity Logic
        intensity_word = "slightly"
        if confidence > 0.9: intensity_word = "overwhelmingly"
        elif confidence > 0.75: intensity_word = "strongly"
        elif confidence > 0.6: intensity_word = "moderately"
        
        reasons.append(f"The text is {intensity_word} {sentiment}.")
        
        # 2. Keyword Logic
        if sentiment == 'positive' and keywords['positive']:
            top_words = [f"'{w[0]}'" for w in keywords['positive'][:2]]
            reasons.append(f"It contains positive markers like {', '.join(top_words)}.")
        elif sentiment == 'negative' and keywords['negative']:
            top_words = [f"'{w[0]}'" for w in keywords['negative'][:2]]
            reasons.append(f"It contains negative markers like {', '.join(top_words)}.")
            
        # 3. Emotion Logic
        # Filter emotions with >20% score
        dominant_emotions = [e for e, s in emotions.items() if s > 0.2]
        if dominant_emotions:
            reasons.append(f"I detected traces of {', '.join(dominant_emotions).lower()}.")
            
        return " ".join(reasons)
