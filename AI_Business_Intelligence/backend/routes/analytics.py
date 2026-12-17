from typing import Optional
from fastapi import APIRouter, Depends
from backend.services.auth_service import current_user
from backend.services.data_service import get_frame
from backend.services import analytics_service as A
from ai.chatbot import insights as _insights
router = APIRouter(prefix="/analytics", tags=["analytics"])

def F(dataset_id: int, region: Optional[str] = None, category: Optional[str] = None, start: Optional[str] = None,
      end: Optional[str] = None, uid: int = Depends(current_user)):
    return get_frame(uid, dataset_id, region, category, start, end)

@router.get("/summary")
def summary(df=Depends(F)): return A.summary(df)
@router.get("/products")
def products(df=Depends(F)): return A.group(df, "product_name", 10)
@router.get("/regions")
def regions(df=Depends(F)): return A.group(df, "region")
@router.get("/categories")
def categories(df=Depends(F)): return A.group(df, "category")
@router.get("/subcategories")
def subcategories(df=Depends(F)): return A.group(df.assign(cat=df.category + " / " + df.sub_category), "cat")
@router.get("/customers")
def customers(df=Depends(F)): return A.group(df, "customer_name", 10)
@router.get("/monthly")
def monthly(df=Depends(F)): return A.monthly(df)
@router.get("/insights")
def insights(df=Depends(F)): return _insights(df)
