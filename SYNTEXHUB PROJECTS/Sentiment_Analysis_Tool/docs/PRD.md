# Product Requirements Document (PRD) - Advanced Sentiment Analysis Tool

## 1. Introduction
The **Advanced Sentiment Analysis Tool** is a high-performance, CLI-based application designed to analyze text sentiment (Positive/Negative) using advanced Machine Learning techniques. It is built for developers and data scientists who need a robust, modular, and trainable sentiment engine without the overhead of heavy deep learning frameworks.

## 2. Goals & Objectives
- **Zero-Config Data**: Automatically download and prepare high-quality datasets (IMDB) if not present.
- **Advanced NLP**: Utilize N-grams, Lemmatization, and TF-IDF to capture nuanced sentiment.
- **High Performance**: Optimized for speed using sparse matrices and efficient vectorization.
- **Modularity**: Strictly separated concerns (Loading, Preprocessing, Training, Inference) for maintainability.
- **Usability**: Simple CLI with clear commands for Training, Evaluation, and Real-time Prediction.

## 3. Functional Requirements

### 3.1 Data Management
- System MUST check for the presence of the training dataset.
- System MUST automatically download the dataset from a reliable public URL if missing.
- Supported Format: CSV (Columns: `text`, `label`).

### 3.2 Preprocessing Pipeline
- **Cleaning**: Remove HTML tags, special characters, and excessive whitespace.
- **Tokenization**: Split text into meaningful tokens.
- **Normalization**: Lowercase text and perform Lemmatization (converting words to base roots).
- **Stopwords**: Remove common non-informative words.

### 3.3 Feature Engineering
- **Vectorization**: Convert text to numerical vectors using `TfidfVectorizer`.
- **N-Grams**: Include Unigrams (1 word) and Bigrams (2 words) to capture context (e.g., "not good").

### 3.4 Model Training
- **Algorithm**: Logistic Regression (robust baseline) or LinearSVC.
- **Tuning**: Ability to perform Hyperparameter Optimization (GridSearch) for best results.
- **Persistence**: Save trained model and vectorizer to disk (`.pkl` files).

### 3.5 Evaluation
- **Metrics**: Output Accuracy, Precision, Recall, and F1-Score.
- **Reporting**: Display a detailed classification report in the terminal.

### 3.6 Interface (CLI)
- `train`: Run the full training pipeline.
- `evaluate`: Run evaluation on test set.
- `predict`: Accept a string input and return sentiment + confidence score.

## 4. Non-Functional Requirements
- **Performance**: Inference time < 50ms per sentence.
- **Code Quality**: Adherence to PEP8 and project-specific linting rules.
- **Documentation**: Comprehensive README and Help menu.
