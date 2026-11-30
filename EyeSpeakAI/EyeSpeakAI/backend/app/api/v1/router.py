from fastapi import APIRouter
from app.api.v1.endpoints import analytics, auth, camera, emergency, gestures, messages, patient, tts

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(emergency.router, prefix="/emergency", tags=["Emergency"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(messages.router, prefix="/messages", tags=["Messages"])
api_router.include_router(gestures.router, prefix="/gestures", tags=["Gestures"])
api_router.include_router(camera.router, prefix="/camera", tags=["Camera"])
api_router.include_router(patient.router, prefix="/patient", tags=["Patient"])
api_router.include_router(tts.router, prefix="/tts", tags=["TTS"])
