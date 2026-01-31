import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
from .config import MODEL_PATH, GRID_SEARCH_PARAMS, RANDOM_STATE
from .utils import logger


class ModelTrainer:
    """
    Trains sentiment classification models.
    """
    
    def __init__(self, use_grid_search: bool = False):
        self.use_grid_search = use_grid_search
        self.model = None
        self.best_params = None
    
    def train(self, X_train, y_train):
        """
        Trains the model with optional GridSearch.
        """
        logger.info("Training Logistic Regression model...")
        
        if self.use_grid_search:
            logger.info("Using GridSearchCV for hyperparameter tuning...")
            base_model = LogisticRegression(
                solver='liblinear',
                random_state=RANDOM_STATE
            )
            
            self.model = GridSearchCV(
                base_model,
                GRID_SEARCH_PARAMS,
                cv=3,
                scoring='f1',
                verbose=1,
                n_jobs=-1
            )
        else:
            self.model = LogisticRegression(
                solver='liblinear',
                C=1.0,
                max_iter=1000,
                random_state=RANDOM_STATE
            )
        
        # Train
        self.model.fit(X_train, y_train)
        
        if self.use_grid_search:
            self.best_params = self.model.best_params_
            logger.info(f"✓ Best parameters: {self.best_params}")
            logger.info(f"  Best CV F1-Score: {self.model.best_score_:.4f}")
        
        logger.info("✓ Model training complete")
    
    def save_model(self, path=MODEL_PATH):
        """
        Saves trained model to disk.
        """
        if self.model is None:
            raise ValueError("No model to save. Train first.")
        
        joblib.dump(self.model, path)
        logger.info(f"✓ Model saved to {path}")
    
    def load_model(self, path=MODEL_PATH):
        """
        Loads model from disk.
        """
        self.model = joblib.load(path)
        logger.info(f"✓ Model loaded from {path}")
    
    def predict(self, X):
        """
        Makes predictions.
        """
        if self.model is None:
            raise ValueError("No model loaded.")
        
        return self.model.predict(X)
    
    def predict_proba(self, X):
        """
        Returns prediction probabilities.
        """
        if self.model is None:
            raise ValueError("No model loaded.")
        
        return self.model.predict_proba(X)
