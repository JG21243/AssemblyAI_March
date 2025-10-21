# Audio Transcription and Q&A Application

This Python application uses AssemblyAI for audio transcription and OpenAI's GPT-4 model for generating answers to user questions based on the transcription. The application provides a web interface using Streamlit.

## Features

1. **Audio File Upload**: Upload audio files in multiple formats (`.m4a`, `.mp3`, `.wav`, `.flac`, `.ogg`, `.webm`)
2. **Audio Transcription**: Transcribe uploaded audio files into text using AssemblyAI
3. **Question Answering**: Enter questions related to the transcribed audio and get AI-generated answers from GPT-4
4. **Download Transcripts**: Save transcripts as text files for future reference
5. **Session Management**: Transcripts persist during your session for easy reference

## Requirements

- Python 3.8 or higher
- AssemblyAI API key
- OpenAI API key

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd AssemblyAI_March
```

2. Install the required Python packages:
```bash
pip install -r requirements.txt
```

3. Set up your API keys in a `.streamlit/secrets.toml` file:
```bash
mkdir -p .streamlit
```

Create `.streamlit/secrets.toml` with the following content:
```toml
assemblyai_api_key = "your-assemblyai-api-key"
openai_key = "your-openai-api-key"
```

**Note**: Never commit the `secrets.toml` file to version control. It's already excluded in `.gitignore`.

## Usage

Run the application using Streamlit:
```bash
streamlit run app.py
```

Open the provided local URL in your web browser (typically `http://localhost:8501`).

### How to Use

1. Upload an audio file using the file uploader
2. Wait for the transcription to complete
3. Review the transcript
4. Enter questions about the audio content
5. Download the transcript if needed

## Configuration

You can modify application settings in `config.py`:
- Maximum file size
- Supported audio formats
- OpenAI model parameters
- Custom error messages

## File Size Limits

The application supports audio files up to 100MB in size. For larger files, consider:
- Splitting the audio into smaller segments
- Compressing the audio file
- Using a lower bitrate

## Security

- API keys are stored securely using Streamlit's secrets management
- File uploads are validated for size and format
- Temporary files are cleaned up after processing
- Error messages are sanitized to prevent information leakage

## Project Structure

```
AssemblyAI_March/
├── app.py              # Main application file
├── config.py           # Configuration constants
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── .streamlit/        # Streamlit configuration (not in git)
    └── secrets.toml   # API keys (not in git)
```

## Troubleshooting

**Transcription fails:**
- Verify your AssemblyAI API key is correct
- Check that your audio file is in a supported format
- Ensure the file size is under 100MB

**Question answering doesn't work:**
- Verify your OpenAI API key is correct
- Check that you have transcribed an audio file first
- Ensure your question is relevant to the transcribed content

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]
