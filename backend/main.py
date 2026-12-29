from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from app.api.v1.router import router as api_router
from app.core.config import settings
from app.core.daily_limit import DailyLimit
import traceback

app = FastAPI(
    title="BuyBuddy API",
    description="Intelligent Product Search Service",
    version="1.0.0"
)

# Global exception handler to catch all unhandled exceptions
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch all unhandled exceptions and return a proper error response."""
    import traceback
    error_trace = traceback.format_exc()
    
    # Skip logging for KeyboardInterrupt (normal shutdown)
    if isinstance(exc, KeyboardInterrupt):
        raise  # Re-raise to allow normal shutdown
    
    try:
        print(f"❌ [Global Handler] Unhandled exception in {request.url.path}: {str(exc)}")
        print(f"❌ [Global Handler] Exception type: {type(exc).__name__}")
        print(f"❌ [Global Handler] Full traceback:")
        print(error_trace)
    except:
        print("❌ [Global Handler] Unhandled exception: [Unable to display error]")
    
    # For /chat endpoint, return ChatResponse-compatible format
    if "/chat" in str(request.url.path):
        return JSONResponse(
            status_code=status.HTTP_200_OK,  # Return 200 with error in response
            content={
                "message": "",
                "structured_query": None,
                "products": [],
                "session_id": None,
                "price_comparison": None,
                "conversational_response": None,
                "product_message": None,
                "error": f"An error occurred: {str(exc)}"
            }
        )
    
    # For other endpoints, return standard error
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": f"An error occurred: {str(exc)}",
            "type": type(exc).__name__
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors gracefully."""
    try:
        print(f"⚠️ Validation error: {exc.errors()}")
    except:
        print("⚠️ Validation error: [Unable to display error]")
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": exc.errors()
        }
    )

daily_limit = DailyLimit(settings.daily_request_limit)


@app.middleware("http")
async def cap_paid_requests(request: Request, call_next):
    paid = request.method == "POST" and request.url.path.rstrip("/") in ("/api/v1/chat", "/api/v1/search")
    if paid and not daily_limit.take():
        return JSONResponse(status_code=429, content={"detail": "This demo reached its daily limit. Try again tomorrow."})
    return await call_next(request)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "BuyBuddy API",
        "version": "1.0.0",
        "docs": "/docs"
    }

