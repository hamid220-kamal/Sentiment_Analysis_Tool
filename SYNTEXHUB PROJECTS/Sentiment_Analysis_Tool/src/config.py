import os
from pathlib import Path

# Project Root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Directories
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
LOGS_DIR = PROJECT_ROOT / "logs"

# Ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Files
DATASET_PATH = DATA_DIR / "imdb_dataset.csv"
MODEL_PATH = MODELS_DIR / "sentiment_model.pkl"
VECTORIZER_PATH = MODELS_DIR / "vectorizer.pkl"

# External URLs
IMDB_DATASET_URL = "https://raw.githubusercontent.com/Ankit152/IMDB-sentiment-analysis/master/IMDB-Dataset.csv"

# Model Parameters
RANDOM_STATE = 42
TEST_SIZE = 0.2

# Vectorizer Config
VECTORIZER_PARAMS = {
    "ngram_range": (1, 2),
    "max_features": 10000,
    "stop_words": "english",
    "lowercase": True
}

# GridSearch Config
GRID_SEARCH_PARAMS = {
    "C": [0.01, 0.1, 1, 10, 100],
    "penalty": ["l2"],
    "max_iter": [1000]
}
