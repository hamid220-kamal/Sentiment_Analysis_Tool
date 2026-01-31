import pandas as pd
import requests
from pathlib import Path
from .config import DATASET_PATH, IMDB_DATASET_URL
from .utils import logger


class DataLoader:
    """
    Handles loading and downloading of datasets.
    """
    
    def __init__(self, dataset_path: Path = DATASET_PATH):
        self.dataset_path = dataset_path
    
    def download_dataset(self, url: str = IMDB_DATASET_URL) -> None:
        """
        Downloads dataset from URL if not found locally.
        """
        logger.info(f"Dataset not found at {self.dataset_path}")
        logger.info(f"Downloading from {url}...")
        
        try:
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            
            # Save to file
            with open(self.dataset_path, 'wb') as f:
                f.write(response.content)
            
            logger.info(f"✓ Dataset downloaded successfully to {self.dataset_path}")
        except Exception as e:
            logger.error(f"Failed to download dataset: {e}")
            raise
    
    def load_data(self) -> pd.DataFrame:
        """
        Loads dataset, downloading if necessary.
        Returns DataFrame with 'review' and 'sentiment' columns.
        """
        # Check if dataset exists
        if not self.dataset_path.exists():
            self.download_dataset()
        
        logger.info(f"Loading dataset from {self.dataset_path}")
        
        try:
            df = pd.read_csv(self.dataset_path)
            
            # Validate columns
            if 'review' not in df.columns or 'sentiment' not in df.columns:
                raise ValueError("Dataset must contain 'review' and 'sentiment' columns")
            
            logger.info(f"✓ Loaded {len(df):,} samples")
            logger.info(f"  Positive: {(df['sentiment'] == 'positive').sum():,}")
            logger.info(f"  Negative: {(df['sentiment'] == 'negative').sum():,}")
            
            return df
        except Exception as e:
            logger.error(f"Failed to load dataset: {e}")
            raise
    
    def get_train_test_split(self, test_size: float = 0.2, random_state: int = 42):
        """
        Loads data and returns train/test split.
        """
        from sklearn.model_selection import train_test_split
        
        df = self.load_data()
        
        X = df['review'].values
        y = df['sentiment'].values
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        logger.info(f"✓ Train set: {len(X_train):,} | Test set: {len(X_test):,}")
        
        return X_train, X_test, y_train, y_test
