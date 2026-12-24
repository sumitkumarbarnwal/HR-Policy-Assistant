
from pydantic import BaseModel
import traceback
from src.assistant import chat_with_hr
from src.tools import get_employee_details
from src.retrieval import ingest_policy_documents
from fastapi import FastAPI, Header, HTTPException, Query
from src.retrieval import hybrid_search, get_connection
from langchain_huggingface import HuggingFaceEmbeddings
from fastapi.responses import StreamingResponse
from src.assistant import stream_hr_assistant


app = FastAPI(
    title="Nimbus HR Policy Assistant API",
    description="API for HR policies, leave balances and holidays",
    version="1.0.0"
)
embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    employee_id: str
    question: str
    answer: str


@app.get("/")
def home():
    return {
        "message": "Nimbus HR Policy Assistant API is running"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    employee_id: str = Header(..., alias="X-Employee-ID")
):

    try:
        # Get employee details from PostgreSQL
        details = get_employee_details(employee_id)

        if not details:
            raise HTTPException(
                status_code=404,
                detail="Employee not found"
            )

        # Get trusted employee information
        answer = chat_with_hr(
            question=request.question,
            authenticated_employee_id=employee_id,
            office=details["office"],
            employee_type=details["employee_type"]
        )

        return ChatResponse(
            employee_id=employee_id,
            question=request.question,
            answer=str(answer)
        )

    except HTTPException:
        raise

    except Exception as e:
        print(f"An error occurred: {e}")
        traceback.print_exc()

    raise HTTPException(
        status_code=500,
        detail="Unable to process your HR request"
    )



@app.post("/chat/stream")
def chat_stream(
    request: ChatRequest,
    employee_id: str = Header(..., alias="X-Employee-ID")
):
    details = get_employee_details(employee_id)

    if not details:
        raise HTTPException(status_code=404, detail="Employee not found")

    return StreamingResponse(
        stream_hr_assistant(
            question=request.question,
            office=details["office"],
            employee_type=details["employee_type"]
        ),
        media_type="text/event-stream"
    )

@app.post("/ingest")
def ingest():

    try:
        result = ingest_policy_documents()
        return result

    except Exception as e:
        print(f"Ingestion error: {e}")
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Unable to ingest policy documents"
        )

@app.get("/search")
def search(
    question: str = Query(..., min_length=1),
    employee_id: str = Header(..., alias="X-Employee-ID")
):

    try:
        # Get authenticated employee details
        details = get_employee_details(employee_id)

        if not details:
            raise HTTPException(
                status_code=404,
                detail="Employee not found"
            )

        # Connect to PostgreSQL
        conn = get_connection()

        try:
            # Perform hybrid search
            results = hybrid_search(
                question=question,
                model=embedding_model,
                conn=conn,
                office=details["office"],
                employee_type=details["employee_type"],
                top_k=5
            )

        finally:
            conn.close()

        return {
            "employee_id": employee_id,
            "question": question,
            "total_results": len(results),
            "results": results
        }

    except HTTPException:
        raise

    except Exception as e:
        print(f"Search error: {e}")
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Unable to search policy documents"
        )