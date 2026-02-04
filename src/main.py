from fastapi import FastAPI, UploadFile, File, HTTPException
from typing import List, Optional
from src.core.rag_engine import RAGEngine
from src.models.query import QueryRequest, QueryResponse
import uvicorn

app = FastAPI(title="ScholarAI API")
rag_engine = RAGEngine()

@app.post("/upload", response_model=dict)
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        content = await file.read()
        paper_id = await rag_engine.process_and_index_pdf(content)
        return {"paper_id": paper_id, "filename": file.filename, "status": "indexed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query", response_model=QueryResponse)
async def query_papers(request: QueryRequest):
    try:
        result = await rag_engine.answer_question(
            request.question, 
            request.paper_ids,
            model_override=request.model
        )
        return QueryResponse(answer=result["answer"], sources=result["sources"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
