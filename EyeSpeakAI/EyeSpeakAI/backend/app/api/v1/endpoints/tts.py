"""Text-to-Speech API endpoints for real Kannada neural speech synthesis."""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.tts.kannada_tts import synthesize_kannada

logger = logging.getLogger("eyespeak.api.tts")

router = APIRouter()


class KannadaTTSRequest(BaseModel):
    """Payload for Kannada text-to-speech synthesis."""

    text: str = Field(..., min_length=1, description="Exact Kannada Unicode text to synthesize.")


@router.post("/kannada", summary="Synthesize Kannada Text to MP3 Audio")
async def post_kannada_tts(payload: KannadaTTSRequest):
    """Synthesize Unicode Kannada text into MP3 audio stream using neural TTS."""
    clean_text = payload.text.strip()
    if not clean_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Speech text cannot be empty.",
        )

    try:
        audio_bytes, engine_used = await synthesize_kannada(clean_text)
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "X-TTS-Engine": engine_used,
                "X-Language": "kn-IN",
                "Cache-Control": "public, max-age=86400",
            },
        )
    except Exception as exc:
        logger.error("[KANNADA TTS] Synthesis error for text '%s': %s", clean_text, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Kannada TTS synthesis failed: {str(exc)}",
        )


@router.get("/kannada", summary="Synthesize Kannada Text via GET query")
async def get_kannada_tts(text: str = Query(..., min_length=1, description="Kannada text")):
    """GET endpoint for easy browser streaming and audio testing."""
    clean_text = text.strip()
    if not clean_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Speech text cannot be empty.",
        )

    try:
        audio_bytes, engine_used = await synthesize_kannada(clean_text)
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "X-TTS-Engine": engine_used,
                "X-Language": "kn-IN",
                "Cache-Control": "public, max-age=86400",
            },
        )
    except Exception as exc:
        logger.error("[KANNADA TTS] Synthesis error for text '%s': %s", clean_text, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Kannada TTS synthesis failed: {str(exc)}",
        )
