"""Voice processing: Speech-to-Text and Text-to-Speech"""
import streamlit as st
import threading
import queue
import time
from typing import Optional, Callable
from config.settings import VOICE_ENABLED, VOICE_LANGUAGE, VOICE_RATE, VOICE_VOLUME

# Try importing speech libraries
try:
    import speech_recognition as sr
    import pyttsx3

    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False


class VoiceProcessor:
    """Handles voice input and output"""

    def __init__(self):
        self.recognizer = None
        self.microphone = None
        self.tts_engine = None
        self.is_listening = False
        self.audio_queue = queue.Queue()

        if VOICE_ENABLED and SPEECH_AVAILABLE:
            self._init_speech()

    def _init_speech(self):
        """Initialize speech recognition and TTS"""
        try:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
            self.microphone = sr.Microphone()

            # Adjust for ambient noise
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

            # Initialize TTS
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', VOICE_RATE)
            self.tts_engine.setProperty('volume', VOICE_VOLUME)

            # Try to set a good voice
            voices = self.tts_engine.getProperty('voices')
            for voice in voices:
                if 'english' in voice.name.lower() or 'en' in voice.id.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break

        except Exception as e:
            st.warning(f"Voice initialization failed: {e}")
            self.recognizer = None
            self.tts_engine = None

    def listen_once(self, timeout: int = 5, phrase_limit: int = 10) -> Optional[str]:
        """Listen for a single phrase"""
        if not self.recognizer or not self.microphone:
            return None

        try:
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_limit
                )

            text = self.recognizer.recognize_google(audio, language=VOICE_LANGUAGE)
            return text.lower()

        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            st.error(f"Speech recognition error: {e}")
            return None
        except Exception as e:
            st.error(f"Microphone error: {e}")
            return None

    def speak(self, text: str, callback: Optional[Callable] = None):
        """Speak text using TTS (non-blocking)"""
        if not self.tts_engine:
            return

        def _speak():
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
                if callback:
                    callback()
            except Exception as e:
                st.warning(f"TTS error: {e}")

        thread = threading.Thread(target=_speak, daemon=True)
        thread.start()

    def speak_sync(self, text: str):
        """Speak text synchronously"""
        if not self.tts_engine:
            return
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            st.warning(f"TTS error: {e}")

    def is_available(self) -> bool:
        """Check if voice features are available"""
        return self.recognizer is not None and self.tts_engine is not None


# Global instance
_voice_processor = None


def get_voice_processor() -> VoiceProcessor:
    """Get singleton voice processor"""
    global _voice_processor
    if _voice_processor is None:
        _voice_processor = VoiceProcessor()
    return _voice_processor