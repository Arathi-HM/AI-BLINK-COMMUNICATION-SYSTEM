"""Kannada Text-to-Speech (TTS) Service.

Synthesizes high-fidelity Kannada speech using Microsoft Edge Neural TTS
(kn-IN-GaganNeural) with automatic Google TTS (gTTS) fallback and persistent disk caching.
"""

import asyncio
import hashlib
import logging
import sys
from pathlib import Path
from typing import Tuple

import edge_tts
from gtts import gTTS

try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass


def _safe_tts_log(text: str, method: str, engine: str, status: str, error: str = "None", size: int = 0):
    """Safely log Kannada TTS events without charmap encoding crashes."""
    try:
        msg = (
            f"\n[KANNADA TTS]\n"
            f"Text: {text}\n"
            f"Method: {method}\n"
            f"Language: kn-IN\n"
            f"Voice/Engine: {engine}\n"
            f"Status: {status} ({size} bytes)\n"
            f"Error: {error}\n"
        )
        if hasattr(sys.stdout, 'buffer'):
            sys.stdout.buffer.write(msg.encode('utf-8', errors='replace'))
            sys.stdout.flush()
        else:
            print(msg)
    except Exception:
        pass


logger = logging.getLogger("eyespeak.tts.kannada")

CACHE_DIR = Path(__file__).resolve().parent.parent.parent / "tts_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

EDGE_VOICE = "kn-IN-GaganNeural"


async def _synthesize_edge(text: str, output_path: Path) -> bool:
    """Synthesize speech using Microsoft Edge Neural TTS."""
    try:
        communicate = edge_tts.Communicate(text, EDGE_VOICE)
        await communicate.save(str(output_path))
        return output_path.exists() and output_path.stat().st_size > 0
    except Exception as e:
        logger.warning("Edge TTS synthesis failed for '%s': %s", text, e)
        return False


def _synthesize_gtts(text: str, output_path: Path) -> bool:
    """Synthesize speech using Google Translate TTS (gTTS)."""
    try:
        tts = gTTS(text=text, lang="kn")
        tts.save(str(output_path))
        return output_path.exists() and output_path.stat().st_size > 0
    except Exception as e:
        logger.warning("gTTS synthesis failed for '%s': %s", text, e)
        return False


def get_cache_path(text: str) -> Path:
    """Generate deterministic file path for cached Kannada audio."""
    text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
    return CACHE_DIR / f"kn_{text_hash}.mp3"


async def synthesize_kannada(text: str) -> Tuple[bytes, str]:
    """Synthesize Kannada text into MP3 audio bytes.

    Checks disk cache first. If cache miss, attempts Microsoft Edge Neural TTS,
    then falls back to Google TTS. Caches successfully generated audio.

    Args:
        text: Unicode Kannada text.

    Returns:
        Tuple of (audio_bytes, engine_used).
    """
    clean_text = text.strip()
    if not clean_text:
        raise ValueError("Empty Kannada text provided for synthesis.")

    cache_file = get_cache_path(clean_text)
    if cache_file.exists() and cache_file.stat().st_size > 0:
        logger.info("[KANNADA TTS] Cache hit for '%s' (%d bytes)", clean_text, cache_file.stat().st_size)
        _safe_tts_log(clean_text, "Backend Disk Cache", f"Cached MP3 ({cache_file.name})", "SUCCESS", "None", cache_file.stat().st_size)
        return cache_file.read_bytes(), "cache"

    temp_file = CACHE_DIR / f"tmp_{cache_file.name}"

    # 1. Try Microsoft Edge Neural Kannada TTS
    success = await _synthesize_edge(clean_text, temp_file)
    engine = f"edge-tts ({EDGE_VOICE})"

    # 2. Fallback to Google TTS if Edge TTS fails
    if not success:
        logger.info("[KANNADA TTS] Edge TTS failed or unavailable, falling back to gTTS...")
        # Run synchronous gTTS in threadpool to avoid blocking async event loop
        success = await asyncio.to_thread(_synthesize_gtts, clean_text, temp_file)
        engine = "gTTS (kn)"

    if not success or not temp_file.exists() or temp_file.stat().st_size == 0:
        if temp_file.exists():
            temp_file.unlink(missing_ok=True)
        _safe_tts_log(clean_text, "Backend Neural Audio Stream", f"{EDGE_VOICE} / gTTS", "ERROR", "All Kannada TTS engines failed", 0)
        raise RuntimeError(f"All Kannada TTS engines failed to synthesize audio for: '{clean_text}'")

    temp_file.replace(cache_file)
    audio_bytes = cache_file.read_bytes()
    logger.info("[KANNADA TTS] Successfully synthesized '%s' via %s (%d bytes)", clean_text, engine, len(audio_bytes))
    _safe_tts_log(clean_text, "Backend Neural Audio Stream", engine, "SUCCESS", "None", len(audio_bytes))
    return audio_bytes, engine


def warm_common_kannada_phrases():
    """Pre-cache common Kannada phrases synchronously or in background."""
    phrases = [
        "ನಮಸ್ಕಾರ. ನನಗೆ ನೀರು ಬೇಕು.",
        "ನನಗೆ ನೀರು ಬೇಕು.",
        "ನನಗೆ ಅನ್ನ ಬೇಕು.",
        "ನನಗೆ ಅನ್ನ ಮತ್ತು ನೀರು ಬೇಕು.",
        "ನನಗೆ ಸಹಾಯ ಬೇಕು.",
        "ನನಗೆ ನೋವಾಗುತ್ತಿದೆ.",
        "ನನಗೆ ವಿಶ್ರಾಂತಿ ಬೇಕು.",
        "ನನಗೆ ವೈದ್ಯರು ಬೇಕು.",
        "ನನಗೆ ಶೌಚಾಲಯ ಬೇಕು.",
        "ಧನ್ಯವಾದಗಳು.",
        "ಹೌದು.",
        "ಇಲ್ಲ.",
    ]
    for p in phrases:
        cache_file = get_cache_path(p)
        if not cache_file.exists():
            try:
                # Use synchronous gTTS or asyncio run for pre-caching
                _synthesize_gtts(p, cache_file)
            except Exception as e:
                logger.warning("Failed to warm cache for phrase '%s': %s", p, e)
