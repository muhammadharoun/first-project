from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from config import get_settings
from routers import auth, account, orders, drivers, restaurants, chat, uploads

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG
)

# CORS middleware - Allow all origins in development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=False,  # Cannot use credentials with wildcard origin
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Include routers
app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(account.router, prefix=settings.API_V1_PREFIX)
app.include_router(orders.router, prefix=settings.API_V1_PREFIX)
app.include_router(drivers.router, prefix=settings.API_V1_PREFIX)
app.include_router(restaurants.router, prefix=settings.API_V1_PREFIX)
app.include_router(chat.router, prefix=settings.API_V1_PREFIX)
app.include_router(uploads.router, prefix=settings.API_V1_PREFIX)

# Mount static files for frontend
# app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")


@app.get("/")
async def root():
    return {
        "message": "Haroon Communication Patterns API",
        "version": "1.0.0",
        "features": {
            "feature1": "Account Management (Request-Response)",
            "feature2": "Order Tracking (Event-Driven/SSE)",
            "feature3": "Driver Location (SSE)",
            "feature4": "Restaurant Notifications (SSE)",
            "feature5": "Customer Support Chat (WebSocket)",
            "feature7": "Menu Item Image Upload (Request-Response + Long Polling)"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
