from fastapi import APIRouter, Depends, HTTPException
from backend.routes.analytics import F
from backend.schemas.data_schema import PredictIn
from backend.services.auth_service import current_user
from backend.services.data_service import get_frame
from ml.predict import predict as _predict
from ml.segmentation import segment
from ml.churn import churn
router = APIRouter(tags=["machine-learning"])

@router.post("/predict")
def predict(b: PredictIn, uid: int = Depends(current_user)):
    try: return _predict(get_frame(uid, b.dataset_id), b.dataset_id, b.months)
    except ValueError as e: raise HTTPException(400, str(e))

@router.get("/ml/segments")
def segments(df=Depends(F)):
    try: return segment(df).to_dict("records")
    except ValueError as e: raise HTTPException(400, str(e))

@router.get("/ml/churn")
def churn_ep(df=Depends(F)):
    try: return churn(df)
    except ValueError as e: raise HTTPException(400, str(e))
