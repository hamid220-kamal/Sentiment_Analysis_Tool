import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from .utils import logger


class Preprocessor:
    """
    Handles text preprocessing: cleaning, tokenization, lemmatization.
    """
    
    def __init__(self):
        self._download_nltk_resources()
        self.lemmatizer = WordNetLemmatizer()
        
        # Custom stopword list: Keep negation and intensifiers
        base_stopwords = set(stopwords.words('english'))
        exemptions = {'not', 'no', 'nor', 'but', 'very', 'too', 'don', "don't", 'ain', 'aren', "aren't", 'couldn', "couldn't", 'didn', "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't", 'isn', "isn't", 'ma', 'mightn', "mightn't", 'mustn', "mustn't", 'needn', "needn't", 'shan', "shan't", 'shouldn', "shouldn't", 'wasn', "wasn't", 'weren', "weren't", 'won', "won't", 'wouldn', "wouldn't"}
        self.stop_words = base_stopwords - exemptions
    
    def _download_nltk_resources(self):
        """
        Downloads required NLTK data if not present.
        """
        try:
            nltk.data.find('corpora/stopwords')
            nltk.data.find('corpora/wordnet')
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            logger.info("Downloading NLTK resources...")
            nltk.download('stopwords', quiet=True)
            nltk.download('wordnet', quiet=True)
            nltk.download('punkt', quiet=True)
            nltk.download('omw-1.4', quiet=True)
    
    def clean_text(self, text: str) -> str:
        """
        Cleans a single text string.
        Removes HTML, special chars, extra whitespace.
        """
        # Remove HTML tags
        text = re.sub(r'<.*?>', '', text)
        
        # Remove non-alphabetic characters (keep spaces)
        text = re.sub(r'[^a-zA-Z\s]', '', text)
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def tokenize_and_lemmatize(self, text: str) -> str:
        """
        Tokenizes, removes stopwords, and lemmatizes.
        """
        # Split into words
        words = text.split()
        
        # Remove stopwords and lemmatize
        words = [
            self.lemmatizer.lemmatize(word) 
            for word in words 
            if word not in self.stop_words
        ]
        
        return ' '.join(words)
    
    def preprocess(self, text: str) -> str:
        """
        Full preprocessing pipeline.
        """
        text = self.clean_text(text)
        text = self.tokenize_and_lemmatize(text)
        return text
    
    def preprocess_batch(self, texts: list) -> list:
        """
        Preprocesses a batch of texts.
        """
        logger.info(f"Preprocessing {len(texts):,} texts...")
        processed = [self.preprocess(text) for text in texts]
        logger.info("✓ Preprocessing complete")
        return processed
