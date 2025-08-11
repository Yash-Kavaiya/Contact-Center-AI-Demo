from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base, create_tables
from routers import auth, ai_context, interactions, routing, quality, workforce, analytics

# Create database tables
create_tables()

app = FastAPI(
    title="Enterprise Contact Center AI",
    description="AI-powered contact center platform with predictive analytics and workforce management",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(ai_context.router, prefix="/api/context", tags=["ai-context"])
app.include_router(interactions.router, prefix="/api/interactions", tags=["interactions"])
app.include_router(routing.router, prefix="/api/routing", tags=["routing"])
app.include_router(quality.router, prefix="/api/quality", tags=["quality"])
app.include_router(workforce.router, prefix="/api/workforce", tags=["workforce"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])

@app.get("/")
async def root():
    return {"message": "Enterprise Contact Center AI Platform"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "contact-center-ai"}