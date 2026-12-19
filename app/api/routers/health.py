from fastapi import APIRouter
router = APIRouter(tags=["health"])
@router.get("/health/live")
def live(): return {"status": "ok"}
@router.get("/health/ready")
def ready(): return {"status": "ready", "provider": "mock"}
@router.get("/metrics")
def metrics(): return "govai_up 1\n"
