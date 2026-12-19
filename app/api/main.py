from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.api.routers import audit, auth, documents, health
from app.db.models import Base
from app.db.session import engine
from shared.errors import GovAIError
from shared.ids import new_correlation_id

app = FastAPI(title="GovAI", version="1.0.0", docs_url="/docs")
@app.on_event("startup")
def startup(): Base.metadata.create_all(engine)
@app.middleware("http")
async def security_headers(request: Request, call_next):
    request_id = new_correlation_id(); response = await call_next(request)
    response.headers.update({"X-Request-ID": request_id, "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer", "Cache-Control": "no-store"})
    return response
@app.exception_handler(GovAIError)
async def known_error(_: Request, exc: GovAIError): return JSONResponse({"code": exc.code, "message": "Request could not be completed"}, status_code=exc.status_code)
app.include_router(auth.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
app.include_router(audit.router, prefix="/api/v1")
app.include_router(health.router, prefix="/api/v1")
