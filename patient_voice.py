# if you dont use pipenv uncomment the following:
# from dotenv import load_dotenv
# load_dotenv()
from dotenv import load_dotenv
load_dotenv()
#Step1: Setup Audio recorder (ffmpeg & portaudio)
# ffmpeg, portaudio, pyaudio
import logging
import speech_recognition as sr
from pydub import AudioSegment
from io import BytesIO

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def record_audio(file_path, timeout=20, phrase_time_limit=None):
    """
    Simplified function to record audio from the microphone and save it as an MP3 file.

    Args:
    file_path (str): Path to save the recorded audio file.
    timeout (int): Maximum time to wait for a phrase to start (in seconds).
    phrase_time_limit (int): Maximum time for the phrase to be recorded (in seconds).
    """
    recognizer = sr.Recognizer()
    
    try:
        with sr.Microphone() as source:
            logging.info("Adjusting for ambient noise...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            logging.info("Start speaking now...")
            
            # Record the audio
            audio_data = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            logging.info("Recording complete.")
            
            # Convert the recorded audio to an MP3 file
            wav_data = audio_data.get_wav_data()
            audio_segment = AudioSegment.from_wav(BytesIO(wav_data))
            audio_segment.export(file_path, format="mp3", bitrate="128k")
            
            logging.info(f"Audio saved to {file_path}")

    except Exception as e:
        logging.error(f"An error occurred: {e}")

audio_filepath="patient_voice_test_for_patient.mp3"
#record_audio(file_path=audio_filepath)

#Step2: Setup Speech to text using Gemini API (CONVERTED FROM GROQ)
import os
from google import genai
from google.genai import types

# CHANGED: GROQ_API_KEY -> GEMINI_API_KEY
GEMINI_API_KEY=os.environ.get("GEMINI_API_KEY")
# CHANGED: whisper-large-v3 -> gemini-2.5-flash
stt_model="gemini-2.5-flash"

def transcribe_with_groq(stt_model, audio_filepath, GROQ_API_KEY):
    """
    CONVERTED: GROQ -> Gemini API transcription
    Maintaining exact same function signature for compatibility
    Uses Gemini's native audio understanding capabilities
    """
    # CHANGED: Groq client -> genai client
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    try:
        # CHANGED: Direct file opening -> bytes reading for Gemini
        with open(audio_filepath, "rb") as audio_file:
            audio_bytes = audio_file.read()
        
        # CHANGED: GROQ audio format -> Gemini Part format
        audio_part = types.Part.from_bytes(
            data=audio_bytes,
            mime_type='audio/mp3'
        )
        
        # CHANGED: GROQ transcription API -> Gemini generate_content
        response = client.models.generate_content(
            model=stt_model,
            contents=['Generate a transcript of the speech.', audio_part]
        )
        
        # CHANGED: transcription.text -> response.text
        return response.text
        
    except FileNotFoundError:
        logging.error(f"Audio file not found: {audio_filepath}")
        return "Error: Audio file not found"
    except Exception as e:
        logging.error(f"Transcription failed: {e}")
        return f"Error: Could not transcribe audio - {str(e)}"

# ADDED: Alternative function with proper Gemini naming for clarity
def transcribe_with_gemini(stt_model, audio_filepath, GEMINI_API_KEY):
    """
    Native Gemini transcription function with proper naming
    Same functionality as transcribe_with_groq but with correct naming
    """
    return transcribe_with_groq(stt_model, audio_filepath, GEMINI_API_KEY)

# Test transcription (commented out)
#result = transcribe_with_groq(stt_model=stt_model, audio_filepath=audio_filepath, GROQ_API_KEY=GEMINI_API_KEY)
#print(f"Transcription: {result}")
