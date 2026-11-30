from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import Request
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    for error in exc.errors():

        if error["type"] == "url_scheme":
            return JSONResponse(
                status_code=422,
                content={
                    "detail": "Only HTTP and HTTPS URLs are allowed"
                }
            )

    return JSONResponse(
        status_code=422,
        content={
            "detail": "Invalid request data"
        }
    )
    