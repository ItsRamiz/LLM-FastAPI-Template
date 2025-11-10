from fastapi import FastAPI
from routes import router
from fastapi import FastAPI, HTTPException, Request
import uuid, time

app = FastAPI(title="Service Chatbot API", version="0.2.0")

@app.middleware("http")
async def add_request_id(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


def create_app() -> FastAPI:
    app.include_router(router, prefix="")
    return app

app = create_app()

