"""
Nova AI Assistant — Voice Engine (Fail-Safe Version)
Uses native Windows SAPI5 for maximum reliability.
"""

import threading
import pyttsx3
import speech_recognition as sr
import numpy as np
import sounddevice as sd
from PyQt6.QtCore import QObject, pyqtSignal
from utils.logger import logger

# Recording parameters
SAMPLE_RATE = 16000
CHANNELS = 1
DTYPE = "int16"

class VoiceEngine(QObject):
    """Fail-safe voice engine using native pyttsx3 (SAPI5)."""

    listening_started = pyqtSignal()
    listening_stopped = pyqtSignal()
    speech_recognized = pyqtSignal(str)
    wake_word_detected = pyqtSignal()
    speech_error = pyqtSignal(str)
    speaking_started = pyqtSignal()
    speaking_finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._recognizer = sr.Recognizer()
        self._is_listening = False
        self._is_speaking = False
        self._wake_word_active = False
        self._mic_available = False
        
        # Initialize pyttsx3 once
        try:
            self._tts = pyttsx3.init()
            self._tts.setProperty('rate', 180)
            self._tts.setProperty('volume', 1.0)
            logger.info("Native TTS engine initialized")
        except Exception as e:
            logger.error(f"Native TTS init failed: {e}")
            self._tts = None

        self._init_mic()

    def _init_mic(self):
        try:
            devices = sd.query_devices()
            input_devices = [d for d in devices if d["max_input_channels"] > 0]
            if input_devices:
                self._mic_available = True
                logger.info("Microphone ready")
        except Exception as e:
            logger.warning(f"Mic check failed: {e}")

    def speak(self, text: str):
        """Speak text using native Windows SAPI5."""
        if not text or not self._tts: return
        
        def _speak_thread():
            try:
                self._is_speaking = True
                self.speaking_started.emit()
                
                # We need a new engine instance for every thread to be safe
                engine = pyttsx3.init()
                engine.setProperty('rate', 180)
                engine.setProperty('volume', 1.0)
                engine.say(text)
                engine.runAndWait()
                engine.stop()
                
            except Exception as e:
                logger.error(f"Native speak failed: {e}")
            finally:
                self._is_speaking = False
                self.speaking_finished.emit()

        threading.Thread(target=_speak_thread, daemon=True).start()

    def listen(self):
        """Record and recognize."""
        def _listen():
            if not self._mic_available: return
            try:
                self._is_listening = True
                self.listening_started.emit()
                data = sd.rec(int(5 * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=CHANNELS, dtype=DTYPE)
                sd.wait()
                self._is_listening = False
                self.listening_stopped.emit()

                wav_bytes = self._numpy_to_wav(data.flatten())
                audio_sr = sr.AudioData(wav_bytes, SAMPLE_RATE, 2)
                text = self._recognizer.recognize_google(audio_sr)
                self.speech_recognized.emit(text)
            except:
                pass
            finally:
                self._is_listening = False
                self.listening_stopped.emit()

        threading.Thread(target=_listen, daemon=True).start()

    def start_wake_word_detection(self):
        if self._wake_word_active: return
        self._wake_word_active = True
        def _loop():
            while self._wake_word_active:
                if self._is_listening or self._is_speaking:
                    import time; time.sleep(1); continue
                try:
                    with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS, dtype=DTYPE) as stream:
                        data, _ = stream.read(SAMPLE_RATE * 2)
                        wav_bytes = self._numpy_to_wav(data)
                        audio_sr = sr.AudioData(wav_bytes, SAMPLE_RATE, 2)
                        text = self._recognizer.recognize_google(audio_sr).lower()
                        if "nova" in text or "hey" in text:
                            self.wake_word_detected.emit()
                            import time; time.sleep(1)
                except: pass
        threading.Thread(target=_loop, daemon=True).start()

    @staticmethod
    def _numpy_to_wav(audio: np.ndarray) -> bytes:
        return audio.astype(np.int16).tobytes()

    @property
    def mic_available(self): return self._mic_available
    @property
    def is_listening(self): return self._is_listening
    @property
    def is_speaking(self): return self._is_speaking
