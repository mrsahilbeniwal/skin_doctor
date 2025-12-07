# if you dont use pipenv uncomment the following:
# from dotenv import load_dotenv
# load_dotenv()
from dotenv import load_dotenv
load_dotenv()
#Step1: Setup Gemini API key (CONVERTED FROM GROQ)
import os

# CHANGED: GROQ_API_KEY -> GEMINI_API_KEY
GEMINI_API_KEY=os.environ.get("GEMINI_API_KEY")

#Step2: Convert image to required format (PRESERVED)
import base64

#image_path="acne.jpg"

def encode_image(image_path):   
    # ENHANCED: Added proper file handling with context manager
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

#Step3: Setup Multimodal LLM (CONVERTED FROM GROQ)
# CHANGED: from groq import Groq -> from google import genai
from google import genai
from google.genai import types

query="Is there something wrong with my face?"
# CHANGED: Llama models -> Gemini models
model="gemini-2.5-flash"  # CHANGED: meta-llama/llama-4-scout-17b-16e-instruct -> gemini-2.5-flash
#model="gemini-1.5-pro"   # Alternative high-accuracy model
#model="gemini-2.0-flash" # Alternative fast model

def analyze_image_with_query(query, model, encoded_image):
    """
    CONVERTED: GROQ -> Gemini multimodal analysis
    Maintains exact same function signature for compatibility
    Uses Gemini's vision capabilities for medical image analysis
    """
    # CHANGED: Groq() -> genai.Client() with API key
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    try:
        # CHANGED: Base64 string -> bytes conversion for Gemini
        image_bytes = base64.b64decode(encoded_image)
        
        # CHANGED: GROQ message format -> Gemini Part format
        image_part = types.Part.from_bytes(
            data=image_bytes,
            mime_type='image/jpeg'  # CHANGED: Auto-detect from base64 -> explicit JPEG
        )
        
        # CHANGED: GROQ chat completion -> Gemini generate_content
        response = client.models.generate_content(
            model=model,
            contents=[query, image_part]  # CHANGED: messages array -> contents array
        )
        
        # CHANGED: chat_completion.choices[0].message.content -> response.text
        return response.text
        
    except Exception as e:
        # ADDED: Enhanced error handling for debugging
        print(f"Image analysis error: {e}")
        return f"Error: Could not analyze image - {str(e)}"

