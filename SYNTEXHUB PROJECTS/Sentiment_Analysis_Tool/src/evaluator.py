from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import numpy as np
from .utils import logger


class Evaluator:
    """
    Evaluates model performance.
    """
    
    def evaluate(self, y_true, y_pred, y_proba=None):
        """
        Generates comprehensive evaluation metrics.
        """
        logger.info("\n" + "="*60)
        logger.info("MODEL EVALUATION RESULTS")
        logger.info("="*60)
        
        # Accuracy
        accuracy = accuracy_score(y_true, y_pred)
        logger.info(f"\n📊 Overall Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        
        # Classification Report
        logger.info("\n📋 Classification Report:")
        report = classification_report(y_true, y_pred, digits=4)
        print(report)
        
        # Confusion Matrix
        cm = confusion_matrix(y_true, y_pred)
        logger.info("\n🔢 Confusion Matrix:")
        logger.info(f"  TN: {cm[0][0]:,} | FP: {cm[0][1]:,}")
        logger.info(f"  FN: {cm[1][0]:,} | TP: {cm[1][1]:,}")
        
        # Additional stats
        if y_proba is not None:
            avg_confidence = np.mean(np.max(y_proba, axis=1))
            logger.info(f"\n🎯 Average Confidence: {avg_confidence:.4f}")
        
        logger.info("="*60 + "\n")
        
        return {
            'accuracy': accuracy,
            'report': report,
            'confusion_matrix': cm
        }
