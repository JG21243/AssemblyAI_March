"""
Audio Transcription and Q&A Application

This application uses AssemblyAI for audio transcription and OpenAI's GPT-4
for answering questions based on the transcribed content.
"""

import os
import tempfile
import logging
from typing import Optional, Tuple
from datetime import datetime

import streamlit as st
import assemblyai as aai
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

import config


# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format=config.LOG_FORMAT
)
logger = logging.getLogger(__name__)


@st.cache_resource
def get_chat_model(api_key: str) -> ChatOpenAI:
    """
    Initialize and cache the ChatOpenAI instance.

    Args:
        api_key: OpenAI API key

    Returns:
        Cached ChatOpenAI instance
    """
    logger.info("Initializing ChatOpenAI model")
    return ChatOpenAI(
        openai_api_key=api_key,
        model=config.OPENAI_MODEL,
        temperature=config.OPENAI_TEMPERATURE,
        max_tokens=config.OPENAI_MAX_TOKENS
    )


def validate_file_size(uploaded_file) -> Tuple[bool, Optional[str]]:
    """
    Validate that the uploaded file size is within limits.

    Args:
        uploaded_file: Streamlit UploadedFile object

    Returns:
        Tuple of (is_valid, error_message)
    """
    if uploaded_file is None:
        return False, "No file uploaded"

    # Get file size in MB
    file_size_mb = uploaded_file.size / (1024 * 1024)

    if file_size_mb > config.MAX_FILE_SIZE_MB:
        error_msg = config.ERROR_FILE_TOO_LARGE.format(
            max_size=config.MAX_FILE_SIZE_MB
        )
        logger.warning(f"File size ({file_size_mb:.2f}MB) exceeds limit")
        return False, error_msg

    logger.info(f"File size validated: {file_size_mb:.2f}MB")
    return True, None


def transcribe_audio(uploaded_file) -> Tuple[Optional[str], Optional[str]]:
    """
    Transcribe an uploaded audio file using AssemblyAI.

    Args:
        uploaded_file: Streamlit UploadedFile object

    Returns:
        Tuple of (transcript_text, error_message)
    """
    temp_file_path = None

    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.tmp') as temp_file:
            temp_file.write(uploaded_file.read())
            temp_file_path = temp_file.name

        logger.info(f"Transcribing audio file: {uploaded_file.name}")

        # Transcribe using AssemblyAI
        transcriber = aai.Transcriber()
        transcript = transcriber.transcribe(temp_file_path)

        # Check if transcription was successful
        if transcript.status == aai.TranscriptStatus.error:
            logger.error(f"Transcription failed: {transcript.error}")
            return None, config.ERROR_TRANSCRIPTION_FAILED

        logger.info("Transcription completed successfully")
        return transcript.text, None

    except Exception as e:
        logger.error(f"Error during transcription: {type(e).__name__}")
        return None, config.ERROR_TRANSCRIPTION_FAILED

    finally:
        # Clean up temporary file
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
                logger.debug(f"Cleaned up temp file: {temp_file_path}")
            except Exception as e:
                logger.warning(f"Failed to delete temp file: {type(e).__name__}")


def generate_answer(
    chat: ChatOpenAI,
    context: str,
    question: str
) -> Tuple[Optional[str], Optional[str]]:
    """
    Generate an answer to a question based on the transcript context.

    Args:
        chat: ChatOpenAI instance
        context: Transcribed text to use as context
        question: User's question

    Returns:
        Tuple of (answer_text, error_message)
    """
    # Validate question length
    if len(question) > config.MAX_QUESTION_LENGTH:
        return None, f"Question exceeds maximum length of {config.MAX_QUESTION_LENGTH} characters"

    try:
        logger.info(f"Generating answer for question: {question[:50]}...")

        messages = [
            SystemMessage(content=config.SYSTEM_PROMPT),
            HumanMessage(content=f"Here is the context: {context}"),
            HumanMessage(content=question)
        ]

        response = chat(messages)
        logger.info("Answer generated successfully")
        return response.content, None

    except Exception as e:
        logger.error(f"Error generating answer: {type(e).__name__}")
        return None, config.ERROR_ANSWER_GENERATION_FAILED


def initialize_session_state() -> None:
    """Initialize Streamlit session state variables."""
    if 'transcript' not in st.session_state:
        st.session_state.transcript = None
    if 'transcript_filename' not in st.session_state:
        st.session_state.transcript_filename = None
    if 'qa_history' not in st.session_state:
        st.session_state.qa_history = []


def main() -> None:
    """Main application entry point."""

    # Initialize session state
    initialize_session_state()

    # Set page config
    st.set_page_config(
        page_title=config.APP_TITLE,
        page_icon=":microphone:",
        layout="wide"
    )

    # Load API keys from secrets
    try:
        assemblyai_api_key = st.secrets["assemblyai_api_key"]
        openai_api_key = st.secrets["openai_key"]
    except KeyError as e:
        st.error(config.ERROR_NO_API_KEY)
        logger.error(f"Missing API key: {e}")
        st.stop()

    # Configure AssemblyAI
    aai.settings.api_key = assemblyai_api_key

    # Initialize ChatOpenAI with caching
    chat = get_chat_model(openai_api_key)

    # Main UI
    st.title(config.APP_TITLE)

    st.markdown("""
    Upload an audio file to transcribe it and ask questions about the content.
    Supported formats: {}
    """.format(", ".join(f"`.{fmt}`" for fmt in config.SUPPORTED_AUDIO_FORMATS)))

    # File uploader
    uploaded_file = st.file_uploader(
        "Choose an audio file",
        type=config.SUPPORTED_AUDIO_FORMATS,
        help=f"Maximum file size: {config.MAX_FILE_SIZE_MB}MB"
    )

    if uploaded_file is not None:
        # Validate file size
        is_valid, error_msg = validate_file_size(uploaded_file)

        if not is_valid:
            st.error(error_msg)
            return

        # Check if this is a new file
        if st.session_state.transcript_filename != uploaded_file.name:
            st.session_state.transcript = None
            st.session_state.transcript_filename = uploaded_file.name
            st.session_state.qa_history = []

        # Transcribe if not already done
        if st.session_state.transcript is None:
            with st.spinner("Transcribing audio... This may take a few minutes."):
                transcript_text, error_msg = transcribe_audio(uploaded_file)

                if error_msg:
                    st.error(error_msg)
                    return

                st.session_state.transcript = transcript_text
                st.success("Transcription completed!")

        # Display transcript
        st.subheader("Transcript")

        # Create two columns for transcript and download button
        col1, col2 = st.columns([4, 1])

        with col1:
            st.write(st.session_state.transcript)

        with col2:
            # Download button
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"transcript_{timestamp}.txt"
            st.download_button(
                label="Download Transcript",
                data=st.session_state.transcript,
                file_name=filename,
                mime="text/plain",
                help="Download the transcript as a text file"
            )

        st.divider()

        # Q&A section
        st.subheader("Ask Questions")

        user_question = st.text_input(
            "Enter your question:",
            max_chars=config.MAX_QUESTION_LENGTH,
            placeholder="What is discussed in the audio?"
        )

        if user_question:
            with st.spinner("Generating answer..."):
                answer, error_msg = generate_answer(
                    chat,
                    st.session_state.transcript,
                    user_question
                )

                if error_msg:
                    st.error(error_msg)
                else:
                    # Add to history
                    st.session_state.qa_history.append({
                        'question': user_question,
                        'answer': answer
                    })

                    # Display current answer
                    st.subheader("Answer")
                    st.markdown(answer)

        # Display Q&A history
        if len(st.session_state.qa_history) > 1:
            st.divider()
            st.subheader("Previous Questions")

            for i, qa in enumerate(reversed(st.session_state.qa_history[:-1])):
                with st.expander(f"Q: {qa['question'][:50]}..."):
                    st.markdown(f"**Question:** {qa['question']}")
                    st.markdown(f"**Answer:** {qa['answer']}")


if __name__ == "__main__":
    main()
