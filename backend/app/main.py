
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.routers import auth, ticket

EXEMPT_PORTAL_HEADER_PATHS = {"/docs", "/redoc", "/openapi.json"}

app = FastAPI()


@app.middleware("http")
async def portal_header_middleware(request: Request, call_next):
    if request.method != "OPTIONS" and request.url.path not in EXEMPT_PORTAL_HEADER_PATHS:
        portal_source = request.headers.get("X-Portal-Source")
        if portal_source != settings.expected_portal_source:
            response = JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"detail": "Missing or invalid X-Portal-Source header"},
            )
            response.headers["X-Assessment-Client"] = settings.assessment_client_header
            return response

    response = await call_next(request)
    response.headers["X-Assessment-Client"] = settings.assessment_client_header
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Assessment-Client"],
)

app.include_router(auth.router)
app.include_router(ticket.router)


