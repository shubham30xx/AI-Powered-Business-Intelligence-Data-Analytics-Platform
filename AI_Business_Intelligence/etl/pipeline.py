"""Extract -> Validate -> Transform -> Load -> Report, with logging and rejected-row error files."""
import hashlib, logging, os, time
from sqlalchemy import text
from database.connection import engine
from etl.extract import extract
from etl.transform import transform
from etl.load import load

os.makedirs("logs", exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.FileHandler("logs/etl.log"), logging.StreamHandler()])
log = logging.getLogger("etl")

def run(user_id: int, filename: str, content: bytes) -> dict:
    h = hashlib.sha256(content).hexdigest()
    with engine.connect() as con:
        if con.execute(text("SELECT 1 FROM datasets WHERE user_id=:u AND file_hash=:h"), {"u": user_id, "h": h}).first():
            raise ValueError("This file was already imported (duplicate upload).")
    try:
        raw = extract(filename, content); total = len(raw)
        clean, rejected = transform(raw)
        if clean.empty: raise ValueError("No valid rows after cleaning.")
        did = load(clean, user_id, filename, h, total)
    except Exception as e:
        log.error("ETL failed for %s: %s", filename, e); raise
    if len(rejected):
        rejected.to_csv(f"logs/rejected_dataset_{did}_{int(time.time())}.csv", index=False)
    log.info("Dataset %s: total=%s loaded=%s rejected=%s", did, total, len(clean), total - len(clean))
    return {"dataset_id": did, "total": total, "loaded": len(clean), "rejected": total - len(clean), "status": "success"}
