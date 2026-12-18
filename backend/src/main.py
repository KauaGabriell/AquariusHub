from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPExceptions

from src.core.config import settings
from src.db.model_registry import configure_models
from src.modules.invites.routes.invite_routes import router as invite_routes
from src.modules.users.routes.user_routes import router as user_routes
from src.modules.workspaces.routes.workspace_routes import router as workspace_routes

configure_models()

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(user_routes, prefix="/users")
app.include_router(workspace_routes, prefix="/workspaces")
app.include_router(invite_routes, prefix="/invites")


class HealthResponse(BaseModel):
    status: int
    message: str


@app.get("/health", name="Verifica saúde da API")
def health() -> HealthResponse:
    return HealthResponse(status=200, message="API OK!")


@app.exception_handler(StarletteHTTPExceptions)
def general_http_exception_handler(
    request: Request, exception: StarletteHTTPExceptions
):
    message = (
        exception.detail
        if exception.detail
        else "An error occured. Plase check your request and try again."
    )

    return JSONResponse(
        status_code=exception.status_code,
        content={"detail": message},
    )


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exception: RequestValidationError):
    validation_errors = [
        {"loc": error["loc"], "msg": error["msg"]} for error in exception.errors()
    ]

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": validation_errors},
    )


@app.exception_handler(Exception)
def global_excpetion_handler(request: Request, exception: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal Server Error"},
    )
