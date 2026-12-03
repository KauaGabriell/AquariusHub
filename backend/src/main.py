from dotenv import load_dotenv
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPExceptions

app = FastAPI()

load_dotenv()


@app.get("/health")
def health():
    return {"message": "API OK!"}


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
