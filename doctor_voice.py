# if you dont use pipenv uncomment the following:
from dotenv import load_dotenv
load_dotenv()

import os
import subprocess
import platform
import pyttsx3  # System TTS as fallback
from google import genai

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

def text_to_speech_with_elevenlabs_old(input_text, output_filepath):
    """
    FIXED: Using system TTS with Gemini text enhancement
    Gemini enhances text, system TTS generates audio
    """
    try:
        # Use Gemini to enhance text for better speech
        client = genai.Client(api_key=GEMINI_API_KEY)
        
        # Enhance text with Gemini for medical context
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[f"Enhance this medical response for clear, professional text-to-speech with natural pauses: {input_text}"]
        )
        
        enhanced_text = response.text
        
        # Use system TTS for audio generation
        engine = pyttsx3.init()
        engine.setProperty('rate', 150)    # Speech rate
        engine.setProperty('volume', 0.9)  # Volume level
        
        # Get voices and set to female if available
        voices = engine.getProperty('voices')
        for voice in voices:
            if 'female' in voice.name.lower() or 'woman' in voice.name.lower():
                engine.setProperty('voice', voice.id)
                break
        
        # Save audio file
        engine.save_to_file(enhanced_text, output_filepath)
        engine.runAndWait()
        
    except Exception as e:
        print(f"TTS Error: {e}")
        # Fallback: Direct system TTS without Gemini enhancement
        try:
            engine = pyttsx3.init()
            engine.save_to_file(input_text, output_filepath)
            engine.runAndWait()
        except Exception as e2:
            print(f"Fallback TTS Error: {e2}")
            raise

def text_to_speech_with_elevenlabs(input_text, output_filepath):
    """
    FIXED: Gemini text enhancement + System TTS + Autoplay
    """
    try:
        # Use Gemini to enhance text for medical consultation
        client = genai.Client(api_key=GEMINI_API_KEY)
        
        # Medical-focused text enhancement
        medical_prompt = f"""Optimize this medical response for text-to-speech delivery:
        - Make it sound natural and conversational
        - Add appropriate pauses with punctuation
        - Keep medical terminology clear
        - Maintain professional, reassuring tone
        
        Original text: {input_text}
        
        Return only the optimized text for speech:"""
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[medical_prompt]
        )
        
        enhanced_text = response.text
        
        # System TTS with medical voice settings
        engine = pyttsx3.init()
        
        # Configure for medical consultation
        engine.setProperty('rate', 140)     # Slightly slower for clarity
        engine.setProperty('volume', 0.9)   # Clear volume
        
        # Try to set female voice for medical consultation
        voices = engine.getProperty('voices')
        for voice in voices:
            if any(keyword in voice.name.lower() for keyword in ['female', 'woman', 'zira', 'susan', 'anna']):
                engine.setProperty('voice', voice.id)
                break
        
        # Generate and save audio
        engine.save_to_file(enhanced_text, output_filepath)
        engine.runAndWait()
        
        # Autoplay functionality (PRESERVED)
        os_name = platform.system()
        try:
            if os_name == "Darwin":  # macOS
                subprocess.run(['afplay', output_filepath])
            elif os_name == "Windows":  # Windows
                subprocess.run(['powershell', '-c', f'(New-Object Media.SoundPlayer "{output_filepath}").PlaySync();'])
            elif os_name == "Linux":  # Linux
                subprocess.run(['aplay', output_filepath])
            else:
                raise OSError("Unsupported operating system")
        except Exception as play_error:
            print(f"Audio playback error: {play_error}")
            # Continue without failing - audio file is still created
        
    except Exception as e:
        print(f"TTS generation failed: {e}")
        
        # Fallback: Direct system TTS without Gemini
        try:
            print("Using fallback TTS...")
            engine = pyttsx3.init()
            engine.setProperty('rate', 140)
            engine.setProperty('volume', 0.9)
            
            engine.save_to_file(input_text, output_filepath)
            engine.runAndWait()
            
        except Exception as fallback_error:
            print(f"Fallback TTS failed: {fallback_error}")
            raise

# Alternative function using gTTS (Google Text-to-Speech)
def text_to_speech_with_gtts(input_text, output_filepath):
    """
    Alternative using gTTS (Google's free TTS service)
    """
    try:
        from gtts import gTTS
        
        # Use Gemini to enhance text first
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[f"Make this medical text more natural for speech: {input_text}"]
        )
        
        enhanced_text = response.text
        
        # Generate speech with gTTS
        tts = gTTS(text=enhanced_text, lang='en', slow=False)
        tts.save(output_filepath)
        
        print(f"Audio saved using gTTS: {output_filepath}")
        
    except ImportError:
        print("gTTS not installed. Using pyttsx3 fallback...")
        text_to_speech_with_elevenlabs(input_text, output_filepath)
    except Exception as e:
        print(f"gTTS error: {e}")
        text_to_speech_with_elevenlabs(input_text, output_filepath)

# Test function
if __name__ == "__main__":
    test_text = "With what I see, I think you have a minor skin irritation that should heal with proper care."
    text_to_speech_with_elevenlabs(test_text, "test_audio.wav")
