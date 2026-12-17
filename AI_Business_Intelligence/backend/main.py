from fastapi import FastAPI
from backend.routes import auth, upload, analytics, prediction, chatbot
app = FastAPI(title="AI Business Intelligence API", version="1.0")
for r in (auth, upload, analytics, prediction, chatbot): app.include_router(r.router)

@app.get("/")
def home(): return {"message": "Business Intelligence API is running"}
@app.get("/health")
def health(): return {"status": "healthy"}
