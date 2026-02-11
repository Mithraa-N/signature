from pydantic import BaseModel
from typing import List, Dict, Optional, Any

class DistributionData(BaseModel):
    hist: List[float]
    bins: List[float]
    entropy: float

class StrokeViz(BaseModel):
    coords: List[List[int]]
    curvature: float

class AnalysisResponse(BaseModel):
    status: str
    is_valid: bool
    rejection_reason: Optional[str] = None
    
    # Forensic Data
    num_strokes: int
    features: Dict[str, List[float]]
    distributions: Dict[str, DistributionData]
    
    # Classification
    prediction: Dict[str, Any]
    
    # Metrics
    confidence: float
    reliable: bool
    
    # Viz data
    viz_strokes: List[StrokeViz]
