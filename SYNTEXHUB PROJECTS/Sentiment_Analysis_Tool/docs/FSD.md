# Functional Specification Document (FSD) - Sentiment Analysis Tool

## 1. System Architecture
The application follows a modular architecture where each component has a single responsibility.

```mermaid
graph TD
    User[User CLI] --> Main[Main Controller]
    Main --> DL[Data Loader]
    Main --> PP[Preprocessor]
    Main --> FE[Feature Extractor]
    Main --> MT[Model Trainer]
    Main --> EV[Evaluator]
    Main --> PR[Predictor]
    
    DL --> RawData[(Raw Data)]
    PP --> Tokenized[(Clean Data)]
    MT --> ModelArtifacts[(Model .pkl)]
    PR --> ModelArtifacts
```

## 2. Component Specifications

### 2.1 Data Loader (`src/data_loader.py`)
- **Input**: URL or local path.
- **Process**:
    1.  Check if `data/imdb_dataset.csv` exists.
    2.  If No: Download from URL (e.g., GitHub raw link of prepared IMDB).
    3.  Load into `pandas.DataFrame`.
- **Output**: DataFrame structure.

### 2.2 Preprocessor (`src/preprocessor.py`)
- **Input**: Raw text string.
- **Process**:
    1.  `re.sub('<.*?>')`: Remove HTML.
    2.  `re.sub('[^a-zA-Z]')`: Keep only letters.
    3.  Tokenize.
    4.  Remove Stopwords (NLTK list).
    5.  Lemmatize (WordNetLemmatizer).
- **Output**: Cleaned string.

### 2.3 Feature Extractor (`src/feature_extractor.py`)
- **Input**: list of strings.
- **Process**: `TfidfVectorizer(ngram_range=(1,2), max_features=5000)`.
- **Output**: Sparse Matrix (X), Vectorizer object.

### 2.4 Model Trainer (`src/model_trainer.py`)
- **Input**: X_train, y_train.
- **Process**:
    1.  Define Pipeline: `LogisticRegression(solver='liblinear')`.
    2.  Optional: `GridSearchCV` for `C` parameter.
    3.  Fit model.
    4.  Save `model.pkl` and `vectorizer.pkl`.
- **Output**: Trained Model object.

### 2.5 Evaluator (`src/evaluator.py`)
- **Input**: Model, X_test, y_test.
- **Process**: `classification_report`.
- **Output**: Printed metrics.

## 3. Data Flow
1.  **Training**: `Data Loader` -> `Preprocessor` -> `Feature Extractor` -> `Model Trainer` -> Save Artifacts.
2.  **Inference**: User Input -> `Load Artifacts` -> `Preprocessor` -> `FE.transform` -> `Model.predict`.

## 4. Technology Stack
- **Language**: Python 3.9+
- **Libraries**:
    - `pandas`: Data manipulation.
    - `scikit-learn`: ML modeling.
    - `nltk`: NLP preprocessing.
    - `joblib`: Model serialization.
    - `click` or `argparse`: CLI.
