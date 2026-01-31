from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from collections import Counter
import re
from .database import Prediction, BatchResult


class Analytics:
    """Generate analytics and insights from prediction history"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_overview_stats(self):
        """Get overall statistics"""
        total_predictions = self.db.query(Prediction).count()
        
        if total_predictions == 0:
            return {
                "total_predictions": 0,
                "positive_count": 0,
                "negative_count": 0,
                "avg_confidence": 0,
                "positive_percentage": 0
            }
        
        positive_count = self.db.query(Prediction).filter(
            Prediction.sentiment == "positive"
        ).count()
        
        negative_count = total_predictions - positive_count
        
        avg_confidence = self.db.query(
            func.avg(Prediction.confidence)
        ).scalar() or 0
        
        return {
            "total_predictions": total_predictions,
            "positive_count": positive_count,
            "negative_count": negative_count,
            "avg_confidence": round(avg_confidence * 100, 2),
            "positive_percentage": round((positive_count / total_predictions) * 100, 2)
        }
    
    def get_recent_predictions(self, limit: int = 20):
        """Get most recent predictions"""
        predictions = self.db.query(Prediction).order_by(
            desc(Prediction.timestamp)
        ).limit(limit).all()
        
        return [{
            "id": p.id,
            "text": p.text[:100] + "..." if len(p.text) > 100 else p.text,
            "sentiment": p.sentiment,
            "confidence": round(p.confidence * 100, 2),
            "timestamp": p.timestamp.isoformat()
        } for p in predictions]
    
    def get_sentiment_trend(self, days: int = 7):
        """Get sentiment trend over last N days"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get predictions grouped by date
        results = self.db.query(
            func.date(Prediction.timestamp).label('date'),
            Prediction.sentiment,
            func.count(Prediction.id).label('count')
        ).filter(
            Prediction.timestamp >= start_date
        ).group_by(
            func.date(Prediction.timestamp),
            Prediction.sentiment
        ).all()
        
        # Organize by date
        trend_data = {}
        for date, sentiment, count in results:
            date_str = str(date)
            if date_str not in trend_data:
                trend_data[date_str] = {"positive": 0, "negative": 0}
            trend_data[date_str][sentiment] = count
        
        # Convert to list format for frontend
        trend_list = []
        for i in range(days):
            date = (datetime.utcnow() - timedelta(days=days-i-1)).date()
            date_str = str(date)
            trend_list.append({
                "date": date_str,
                "positive": trend_data.get(date_str, {}).get("positive", 0),
                "negative": trend_data.get(date_str, {}).get("negative", 0)
            })
        
        return trend_list
    
    def get_confidence_distribution(self):
        """Get distribution of confidence scores"""
        predictions = self.db.query(Prediction.confidence).all()
        
        if not predictions:
            return {
                "low": 0,
                "medium": 0,
                "high": 0,
                "very_high": 0
            }
        
        distribution = {
            "low": 0,      # 50-60%
            "medium": 0,   # 60-75%
            "high": 0,     # 75-90%
            "very_high": 0 # 90-100%
        }
        
        for (conf,) in predictions:
            conf_pct = conf * 100
            if conf_pct < 60:
                distribution["low"] += 1
            elif conf_pct < 75:
                distribution["medium"] += 1
            elif conf_pct < 90:
                distribution["high"] += 1
            else:
                distribution["very_high"] += 1
        
        return distribution
    
    def get_top_keywords(self, sentiment: str = None, limit: int = 10):
        """Extract top keywords from predictions"""
        query = self.db.query(Prediction)
        
        if sentiment:
            query = query.filter(Prediction.sentiment == sentiment)
        
        predictions = query.all()
        
        # Extract all keywords
        all_keywords = []
        for p in predictions:
            if sentiment == "positive" or sentiment is None:
                keywords = p.keywords_positive.split(",") if p.keywords_positive else []
                all_keywords.extend([k.strip() for k in keywords if k.strip()])
            if sentiment == "negative" or sentiment is None:
                keywords = p.keywords_negative.split(",") if p.keywords_negative else []
                all_keywords.extend([k.strip() for k in keywords if k.strip()])
        
        # Count frequency
        keyword_counts = Counter(all_keywords)
        
        # Return top N
        return [
            {"word": word, "count": count}
            for word, count in keyword_counts.most_common(limit)
        ]
    
    def get_batch_history(self, limit: int = 10):
        """Get batch analysis history"""
        batches = self.db.query(BatchResult).order_by(
            desc(BatchResult.timestamp)
        ).limit(limit).all()
        
        return [{
            "id": b.id,
            "filename": b.filename,
            "total_count": b.total_count,
            "positive_count": b.positive_count,
            "negative_count": b.negative_count,
            "avg_confidence": round(b.avg_confidence * 100, 2),
            "timestamp": b.timestamp.isoformat()
        } for b in batches]
