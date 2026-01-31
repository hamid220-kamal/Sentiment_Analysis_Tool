#!/usr/bin/env python3
"""
Advanced Sentiment Analysis Tool - CLI
A modular, high-performance sentiment analyzer with auto-downloading datasets.
"""

import click
from pathlib import Path

from src.data_loader import DataLoader
from src.preprocessor import Preprocessor
from src.feature_extractor import FeatureExtractor
from src.model_trainer import ModelTrainer
from src.evaluator import Evaluator
from src.predictor import Predictor
from src.config import RANDOM_STATE, TEST_SIZE
from src.utils import logger


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    🎭 Advanced Sentiment Analysis Tool
    
    A powerful CLI for training and using sentiment classification models.
    """
    pass


@cli.command()
@click.option('--grid-search', is_flag=True, help='Use GridSearch for hyperparameter tuning (slower but more accurate)')
def train(grid_search):
    """
    Train the sentiment analysis model.
    """
    logger.info("🚀 Starting Training Pipeline...")
    
    # Load data
    data_loader = DataLoader()
    X_train, X_test, y_train, y_test = data_loader.get_train_test_split(
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE
    )
    
    # Preprocess
    preprocessor = Preprocessor()
    X_train_clean = preprocessor.preprocess_batch(X_train.tolist())
    X_test_clean = preprocessor.preprocess_batch(X_test.tolist())
    
    # Feature extraction
    feature_extractor = FeatureExtractor()
    X_train_vec = feature_extractor.fit_transform(X_train_clean)
    X_test_vec = feature_extractor.transform(X_test_clean)
    
    # Save vectorizer
    feature_extractor.save_vectorizer()
    
    # Train model
    model_trainer = ModelTrainer(use_grid_search=grid_search)
    model_trainer.train(X_train_vec, y_train)
    
    # Save model
    model_trainer.save_model()
    
    # Evaluate on test set
    logger.info("\n🔍 Evaluating on Test Set...")
    y_pred = model_trainer.predict(X_test_vec)
    y_proba = model_trainer.predict_proba(X_test_vec)
    
    evaluator = Evaluator()
    evaluator.evaluate(y_test, y_pred, y_proba)
    
    logger.info("✅ Training pipeline complete!")


@cli.command()
def evaluate():
    """
    Evaluate the trained model on test data.
    """
    logger.info("🔍 Running Evaluation...")
    
    # Load data
    data_loader = DataLoader()
    X_train, X_test, y_train, y_test = data_loader.get_train_test_split()
    
    # Preprocess
    preprocessor = Preprocessor()
    X_test_clean = preprocessor.preprocess_batch(X_test.tolist())
    
    # Load feature extractor
    feature_extractor = FeatureExtractor()
    feature_extractor.load_vectorizer()
    X_test_vec = feature_extractor.transform(X_test_clean)
    
    # Load model
    model_trainer = ModelTrainer()
    model_trainer.load_model()
    
    # Predict
    y_pred = model_trainer.predict(X_test_vec)
    y_proba = model_trainer.predict_proba(X_test_vec)
    
    # Evaluate
    evaluator = Evaluator()
    evaluator.evaluate(y_test, y_pred, y_proba)


@cli.command()
@click.argument('text', required=False)
@click.option('--interactive', '-i', is_flag=True, help='Enter interactive mode')
def predict(text, interactive):
    """
    Predict sentiment for input text.
    
    Examples:
        sentiment predict "I love this movie!"
        sentiment predict --interactive
    """
    predictor = Predictor()
    predictor.load_models()
    
    if interactive:
        logger.info("🎭 Interactive Prediction Mode (type 'exit' to quit)\n")
        while True:
            try:
                user_input = input("Enter text: ").strip()
                if user_input.lower() in ['exit', 'quit', 'q']:
                    logger.info("Goodbye! 👋")
                    break
                
                if not user_input:
                    continue
                
                result = predictor.predict_single(user_input)
                
                # Format output
                sentiment = result['sentiment'].upper()
                confidence = result['confidence'] * 100
                
                # Color coding (for terminal)
                emoji = "😊" if sentiment == "POSITIVE" else "😞"
                
                print(f"\n{emoji} Sentiment: {sentiment}")
                print(f"   Confidence: {confidence:.2f}%")
                print(f"   Positive: {result['probabilities']['positive']*100:.2f}%")
                print(f"   Negative: {result['probabilities']['negative']*100:.2f}%\n")
                
            except KeyboardInterrupt:
                logger.info("\nGoodbye! 👋")
                break
    else:
        if not text:
            click.echo("Error: Provide text or use --interactive mode")
            return
        
        result = predictor.predict_single(text)
        
        sentiment = result['sentiment'].upper()
        confidence = result['confidence'] * 100
        emoji = "😊" if sentiment == "POSITIVE" else "😞"
        
        click.echo(f"\n{emoji} Sentiment: {sentiment}")
        click.echo(f"   Confidence: {confidence:.2f}%")
        click.echo(f"   Positive: {result['probabilities']['positive']*100:.2f}%")
        click.echo(f"   Negative: {result['probabilities']['negative']*100:.2f}%\n")


if __name__ == '__main__':
    cli()
