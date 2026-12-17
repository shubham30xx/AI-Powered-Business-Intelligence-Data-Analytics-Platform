from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy import text
from database.connection import engine
from etl import pipeline
from backend.services.auth_service import current_user
router = APIRouter(tags=["datasets"])

@router.post("/upload")
async def upload(file: UploadFile = File(...), uid: int = Depends(current_user)):
    if not file.filename.lower().endswith((".csv", ".xlsx", ".xls")): raise HTTPException(400, "Only CSV or Excel files are supported")
    try: return pipeline.run(uid, file.filename, await file.read())
    except ValueError as e: raise HTTPException(400, str(e))

@router.get("/datasets")
def datasets(uid: int = Depends(current_user)):
    with engine.connect() as con:
        rows = con.execute(text("SELECT id,name,total,loaded,rejected,status,uploaded_at FROM datasets WHERE user_id=:u ORDER BY id DESC"), {"u": uid})
        return [{**r._mapping, "uploaded_at": str(r.uploaded_at)} for r in rows]

@router.delete("/datasets/{dataset_id}")
def delete(dataset_id: int, uid: int = Depends(current_user)):
    with engine.begin() as con:
        if not con.execute(text("SELECT 1 FROM datasets WHERE id=:d AND user_id=:u"), {"d": dataset_id, "u": uid}).first(): raise HTTPException(404, "Dataset not found")
        for t in ["orders", "customers", "products"]: con.execute(text(f"DELETE FROM {t} WHERE dataset_id=:d"), {"d": dataset_id})
        con.execute(text("DELETE FROM datasets WHERE id=:d"), {"d": dataset_id})
    return {"deleted": dataset_id}
