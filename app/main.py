from fastapi import FastAPI

from app.api.merchants import router as merchant_router
from app.api.payments import router as payment_router
from app.api.payment_events import router as payment_event_router
from app.api.analytics import router as analytics_router
from app.api.spike_detection import router as spike_router
from app.api.failure_investigation import router as failure_investigation_router
from app.api.merchant_investigation import router as merchant_investigation_router
from app.api.investigations import router as investigations_router
from app.api.reports import router as reports_router
from app.api.agent import router as agent_router

app = FastAPI(
    title="RazorPilot API",
    description="AI-powered payment operations investigation agent",
    version="0.1.0",
)

app.include_router(merchant_router)
app.include_router(payment_router)
app.include_router(payment_event_router)
app.include_router(analytics_router)
app.include_router(spike_router)
app.include_router(failure_investigation_router)
app.include_router(merchant_investigation_router)
app.include_router(investigations_router)
app.include_router(reports_router)
app.include_router(agent_router)

@app.get("/")
def root():
    return {"message": "Welcome to RazorPilot", "status": "running"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "RazorPilot API"}