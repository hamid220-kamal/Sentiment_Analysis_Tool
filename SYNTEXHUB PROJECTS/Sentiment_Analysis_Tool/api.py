from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Optional
import pandas as pd
import io
from datetime import datetime

from src.predictor import Predictor
from src.database import get_db, Prediction, BatchResult
from src.analytics import Analytics
from src.utils import logger

# Initialize FastAPI app
app = FastAPI(
    title="Advanced Sentiment Analysis API",
    description="High-performance sentiment analysis with ML",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize predictor (load models on startup)
predictor = Predictor()

@app.on_event("startup")
async def startup_event():
    """Load ML models on startup"""
    try:
        predictor.load_models()
        logger.info("✓ API server ready")
    except Exception as e:
        logger.error(f"Failed to load models: {e}")
        raise


# Pydantic models for request/response
class PredictRequest(BaseModel):
    text: str
    save_to_history: bool = True


class PredictResponse(BaseModel):
    sentiment: str
    confidence: float
    intensity: int
    probabilities: dict
    keywords: dict
    emotions: dict
    entities: list
    reasoning: str # NEW

class BatchPredictResponse(BaseModel):
    results: List[dict]
    summary: dict


# API Endpoints

@app.get("/")
async def root():
    """API health check"""
    return {
        "status": "online",
        "version": "2.0.0",
        "models_loaded": predictor.is_loaded
    }


@app.post("/api/predict", response_model=PredictResponse)
async def predict_text(
    request: PredictRequest,
    db: Session = Depends(get_db)
):
    """
    Predict sentiment for a single text input
    """
    if not request.text or len(request.text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    if len(request.text) > 5000:
        raise HTTPException(status_code=400, detail="Text too long (max 5000 chars)")
    
    try:
        # Get prediction
        result = predictor.predict_single(request.text)
        
        # Save to database if requested
        if request.save_to_history:
            prediction_record = Prediction(
                text=request.text,
                sentiment=result['sentiment'],
                confidence=result['confidence'],
                intensity=result['intensity'],
                keywords_positive=",".join(result['keywords']['positive']),
                keywords_negative=",".join(result['keywords']['negative'])
            )
            db.add(prediction_record)
            db.commit()
        
        return PredictResponse(
            sentiment=result['sentiment'],
            confidence=round(result['confidence'], 4),
            intensity=result['intensity'],
            probabilities={
                'positive': round(result['probabilities']['positive'], 4),
                'negative': round(result['probabilities']['negative'], 4)
            },
            keywords=result['keywords'],
            emotions=result.get('emotions', {}),
            entities=result.get('entities', []),
            reasoning=result.get('reasoning', "Analysis complete.")
        )
    
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/predict-batch")
async def predict_batch(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Predict sentiment for batch of texts from CSV file
    Expected CSV format: column named 'text'
    """
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    try:
        # Read CSV
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
        
        if 'text' not in df.columns:
            raise HTTPException(status_code=400, detail="CSV must have 'text' column")
        
        texts = df['text'].astype(str).tolist()
        
        if len(texts) > 1000:
            raise HTTPException(status_code=400, detail="Max 1000 texts per batch")
        
        # Get predictions
        results = predictor.predict_batch(texts)
        
        # Calculate summary stats
        positive_count = sum(1 for r in results if r['sentiment'] == 'positive')
        negative_count = len(results) - positive_count
        avg_confidence = sum(r['confidence'] for r in results) / len(results)
        
        # Save batch result
        batch_record = BatchResult(
            filename=file.filename,
            total_count=len(results),
            positive_count=positive_count,
            negative_count=negative_count,
            avg_confidence=avg_confidence
        )
        db.add(batch_record)
        
        # Save individual predictions
        for r in results:
            pred_record = Prediction(
                text=r['text'][:500],  # Truncate for storage
                sentiment=r['sentiment'],
                confidence=r['confidence'],
                intensity=r['intensity'],
                keywords_positive=",".join(r['keywords']['positive']),
                keywords_negative=",".join(r['keywords']['negative'])
            )
            db.add(pred_record)
        
        db.commit()
        
        return {
            "results": results,
            "summary": {
                "total": len(results),
                "positive": positive_count,
                "negative": negative_count,
                "avg_confidence": round(avg_confidence, 4),
                "positive_percentage": round((positive_count / len(results)) * 100, 2)
            }
        }
    
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="CSV file is empty")
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/history")
async def get_history(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get prediction history"""
    analytics = Analytics(db)
    return analytics.get_recent_predictions(limit)


@app.get("/api/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """Get overall statistics and analytics"""
    analytics = Analytics(db)
    
    return {
        "overview": analytics.get_overview_stats(),
        "trend": analytics.get_sentiment_trend(days=7),
        "confidence_distribution": analytics.get_confidence_distribution(),
        "top_keywords": {
            "positive": analytics.get_top_keywords("positive", limit=10),
            "negative": analytics.get_top_keywords("negative", limit=10)
        }
    }


@app.delete("/api/history/{prediction_id}")
async def delete_prediction(
    prediction_id: int,
    db: Session = Depends(get_db)
):
    """Delete a prediction from history"""
    prediction = db.query(Prediction).filter(Prediction.id == prediction_id).first()
    
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    
    db.delete(prediction)
    db.commit()
    
    return {"message": "Prediction deleted successfully"}


@app.delete("/api/history")
async def clear_history(db: Session = Depends(get_db)):
    """Clear all prediction history"""
    db.query(Prediction).delete()
    db.query(BatchResult).delete()
    db.commit()
    
    return {"message": "History cleared successfully"}


from fastapi.staticfiles import StaticFiles

# ... (End of file)

# Mount frontend as static files
from fastapi.staticfiles import StaticFiles
import os

# Mount frontend as static files
from fastapi.staticfiles import StaticFiles
import os

# Ensure frontend path is correct relative to api.py
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "frontend"))
logger.info(f"Mounting frontend from: {frontend_path}")

if os.path.exists(frontend_path):
    if os.path.exists(os.path.join(frontend_path, "index.html")):
        logger.info("Found index.html in frontend directory")
    else:
        logger.warning("index.html NOT found in frontend directory")
        
    app.mount("/app", StaticFiles(directory=frontend_path, html=True), name="frontend")
else:
    logger.warning("Frontend directory not found at " + frontend_path)

if __name__ == "__main__":
    import uvicorn
    # Use 127.0.0.1 explicitly to match browser behavior
    uvicorn.run(app, host="127.0.0.1", port=8000)
