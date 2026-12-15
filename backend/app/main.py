from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.config import GEMINI_API_KEY, GEMINI_MODEL, MODEL_NAME, OPENAI_API_KEY
from backend.app.db import init_db
from backend.app.auth import get_current_user
from backend.app.routes.auth import router as auth_router
from backend.app.routes.chat import router as api_router
from backend.app.routes.memory import router as memory_router

app = FastAPI(title='Jarvis API', version='0.5.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:3000', 'http://127.0.0.1:3000'],
    allow_credentials=False,
    allow_methods=['GET', 'POST', 'PATCH', 'DELETE'],
    allow_headers=['Authorization', 'Content-Type'],
)

init_db()
app.include_router(auth_router)
app.include_router(api_router)
app.include_router(memory_router)


@app.get('/health')
def health() -> dict[str, str | bool]:
    if GEMINI_API_KEY:
        provider = 'gemini'
        model = GEMINI_MODEL
    elif OPENAI_API_KEY:
        provider = 'openai'
        model = MODEL_NAME
    else:
        provider = 'none'
        model = ''

    return {
        'status': 'ok',
        'service': 'jarvis-backend',
        'ai_configured': bool(provider != 'none'),
        'ai_provider': provider,
        'ai_model': model,
    }
