"""
Configuration constants for the Audio Transcription and Q&A application.
"""

# File upload settings
MAX_FILE_SIZE_MB = 100
SUPPORTED_AUDIO_FORMATS = ["m4a", "mp3", "wav", "flac", "ogg", "webm"]

# API settings
OPENAI_MODEL = "gpt-4"
OPENAI_TEMPERATURE = 0.7
OPENAI_MAX_TOKENS = 1000

# UI settings
APP_TITLE = "Audio Transcription and Summary Generator"
MAX_QUESTION_LENGTH = 500

# System prompts
SYSTEM_PROMPT = """You are a friendly research assistant. Your task is to use the provided context (an AI transcription of a user-uploaded audio file) to answer the user's questions accurately in an organized, concise, readable format. Always use markdown syntax like **bold** to improve readability."""

# Error messages
ERROR_FILE_TOO_LARGE = "File size exceeds the maximum limit of {max_size}MB. Please upload a smaller file."
ERROR_TRANSCRIPTION_FAILED = "Failed to transcribe the audio file. Please try again or upload a different file."
ERROR_ANSWER_GENERATION_FAILED = "Failed to generate an answer. Please try again."
ERROR_NO_API_KEY = "API key not configured. Please check your secrets configuration."
ERROR_INVALID_FILE_TYPE = "Invalid file type. Supported formats: {formats}"

# Logging
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"
