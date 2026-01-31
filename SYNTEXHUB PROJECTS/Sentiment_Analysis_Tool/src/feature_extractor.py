import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from .config import VECTORIZER_PATH, VECTORIZER_PARAMS
from .utils import logger


class FeatureExtractor:
    """
    Converts text to numerical features using TF-IDF vectorization.
    """
    
    def __init__(self, vectorizer_params: dict = None):
        self.vectorizer_params = vectorizer_params or VECTORIZER_PARAMS
        self.vectorizer = TfidfVectorizer(**self.vectorizer_params)
        self.is_fitted = False
    
    def fit_transform(self, texts: list):
        """
        Fits the vectorizer and transforms texts.
        """
        logger.info("Fitting TF-IDF vectorizer...")
        X = self.vectorizer.fit_transform(texts)
        self.is_fitted = True
        
        logger.info(f"✓ Vectorized to shape: {X.shape}")
        logger.info(f"  Features: {X.shape[1]:,}")
        logger.info(f"  Sparsity: {(1 - X.nnz / (X.shape[0] * X.shape[1])) * 100:.2f}%")
        
        return X
    
    def transform(self, texts: list):
        """
        Transforms texts using fitted vectorizer.
        """
        if not self.is_fitted:
            raise ValueError("Vectorizer not fitted. Call fit_transform first.")
        
        return self.vectorizer.transform(texts)
    
    def save_vectorizer(self, path=VECTORIZER_PATH):
        """
        Saves the vectorizer to disk.
        """
        if not self.is_fitted:
            raise ValueError("Cannot save unfitted vectorizer.")
        
        joblib.dump(self.vectorizer, path)
        logger.info(f"✓ Vectorizer saved to {path}")
    
    def load_vectorizer(self, path=VECTORIZER_PATH):
        """
        Loads vectorizer from disk.
        """
        self.vectorizer = joblib.load(path)
        self.is_fitted = True
        logger.info(f"✓ Vectorizer loaded from {path}")
    
    def get_feature_names(self):
        """
        Returns feature names (vocabulary).
        """
        if not self.is_fitted:
            return []
        return self.vectorizer.get_feature_names_out()
