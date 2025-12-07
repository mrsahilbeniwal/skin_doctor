from dotenv import load_dotenv
load_dotenv()

# TrueSkin (Demo) - Minimal Professional UI
import os
import gradio as gr

# PRESERVED: Import statements remain the same (functions internally converted to Gemini)
from doctor_brain import encode_image, analyze_image_with_query
from patient_voice import record_audio, transcribe_with_groq
from doctor_voice import text_to_speech_with_gtts, text_to_speech_with_elevenlabs

#load_dotenv()

# PRESERVED: System prompt unchanged - medical consultation instructions
system_prompt="""You have to act as a professional doctor, i know you are not but this is for learning purpose. 
            What's in this image?. Do you find anything wrong with it medically? 
            If you make a differential, suggest some remedies for them. Donot add any numbers or special characters in 
            your response. Your response should be in one long paragraph. Also always answer as if you are answering to a real person.
            Donot say 'In the image I see' but say 'With what I see, I think you have ....'
            Dont respond as an AI model in markdown, your answer should mimic that of an actual doctor not an AI bot, 
            Keep your answer concise (max 2 sentences). No preamble, start your answer right away please"""

# MINIMAL: Clean professional CSS with white + blue theme
minimal_css = """
.gradio-container {
    background: #ffffff;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.main-title {
    text-align: center;
    color: #1e40af;
    font-weight: 600;
    font-size: 2rem;
    margin: 30px 0;
    letter-spacing: -0.02em;
}

.consultation-panel {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 24px;
    margin: 20px 0;
}

.results-panel {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 24px;
    margin: 20px 0;
}

.section-header {
    color: #334155;
    font-size: 1.1rem;
    font-weight: 500;
    margin-bottom: 16px;
}

.analyze-button {
    background: #2563eb !important;
    border: none !important;
    color: white !important;
    padding: 12px 32px !important;
    border-radius: 6px !important;
    font-weight: 500 !important;
    margin: 20px auto !important;
    display: block !important;
}

.analyze-button:hover {
    background: #1d4ed8 !important;
}
"""

def process_inputs(audio_filepath, image_filepath):
    """
    CONVERTED: GROQ/ElevenLabs -> Gemini-only processing
    Maintains exact same functionality with full Gemini backend
    """
    try:
        # CHANGED: GROQ_API_KEY -> GEMINI_API_KEY, whisper-large-v3 -> gemini-2.5-flash
        if audio_filepath and os.path.exists(audio_filepath):
            speech_to_text_output = transcribe_with_groq(
                GROQ_API_KEY=os.environ.get("GEMINI_API_KEY"),  # CHANGED: API key
                audio_filepath=audio_filepath,
                stt_model="gemini-2.5-flash"  # CHANGED: whisper-large-v3 -> gemini-2.5-flash
            )
        else:
            speech_to_text_output = "No audio provided or file not found"

        # CHANGED: Llama model -> Gemini model, enhanced error handling
        if image_filepath and os.path.exists(image_filepath):
            doctor_response = analyze_image_with_query(
                query=system_prompt + " " + speech_to_text_output,  # ENHANCED: Added space separator
                encoded_image=encode_image(image_filepath), 
                model="gemini-2.5-flash"  # CHANGED: meta-llama/llama-4-scout-17b-16e-instruct -> gemini-2.5-flash
            )
        else:
            doctor_response = "No image provided for me to analyze"

        # FIXED: Output filename mismatch - changed final.mp3 -> Temp.mp3
        text_to_speech_with_elevenlabs(
            input_text=doctor_response, 
            output_filepath="Temp.mp3"  # FIXED: final.mp3 -> Temp.mp3 to match Gradio output
        )

        # CHANGED: Return audio file path instead of function result
        return speech_to_text_output, doctor_response, "Temp.mp3"
        
    except Exception as e:
        # ADDED: Comprehensive error handling for debugging
        error_message = f"Processing error: {str(e)}"
        print(error_message)  # For debugging
        
        # Return error states that won't break the UI
        return f"Error in transcription: {str(e)}", f"Error in analysis: {str(e)}", None

# ADDED: Alternative processing function with enhanced medical analysis
def process_inputs_enhanced(audio_filepath, image_filepath):
    """
    ADDED: Enhanced processing with better medical context
    Uses specialized medical functions from converted modules
    """
    try:
        # Enhanced transcription with medical context
        if audio_filepath and os.path.exists(audio_filepath):
            speech_to_text_output = transcribe_with_groq(
                GROQ_API_KEY=os.environ.get("GEMINI_API_KEY"),
                audio_filepath=audio_filepath,
                stt_model="gemini-2.5-flash"
            )
        else:
            speech_to_text_output = "No audio input detected"

        # Enhanced medical image analysis
        if image_filepath and os.path.exists(image_filepath):
            # Use specialized medical analysis if available
            try:
                from brain_of_the_doctor import analyze_medical_image_with_gemini
                doctor_response = analyze_medical_image_with_gemini(
                    query=system_prompt + " Patient says: " + speech_to_text_output,
                    model="gemini-2.5-flash",
                    encoded_image=encode_image(image_filepath),
                    medical_context="dermatology"  # Default to dermatology for skin conditions
                )
            except ImportError:
                # Fallback to standard analysis
                doctor_response = analyze_image_with_query(
                    query=system_prompt + " " + speech_to_text_output,
                    encoded_image=encode_image(image_filepath),
                    model="gemini-2.5-flash"
                )
        else:
            doctor_response = "I need to see an image to provide a medical assessment. Please upload an image of the area of concern."

        # Enhanced TTS with medical voice styling
        try:
            from voice_of_the_doctor import text_to_speech_with_gemini_medical
            text_to_speech_with_gemini_medical(
                input_text=doctor_response,
                output_filepath="Temp.mp3",
                voice_style="professional"  # Professional medical voice
            )
        except ImportError:
            # Fallback to standard TTS
            text_to_speech_with_elevenlabs(
                input_text=doctor_response,
                output_filepath="Temp.mp3"
            )

        return speech_to_text_output, doctor_response, "Temp.mp3"
        
    except Exception as e:
        error_message = f"Enhanced processing error: {str(e)}"
        print(error_message)
        return f"Audio Error: {str(e)}", f"Analysis Error: {str(e)}", None

# MINIMAL: Clean professional Gradio interface
with gr.Blocks(
    theme=gr.themes.Default(
        primary_hue="blue",
        secondary_hue="slate",
        neutral_hue="slate"
    ),
    css=minimal_css,
    title="TrueSkin (Demo)"
) as iface:
    
    # MINIMAL: Clean header
    gr.HTML('<div class="main-title">TrueSkin (Demo)</div>')
    
    # MINIMAL: Input section
    with gr.Group(elem_classes="consultation-panel"):
        with gr.Row():
            with gr.Column():
                gr.HTML('<div class="section-header">Voice Input</div>')
                audio_input = gr.Audio(
                    sources=["microphone"],
                    type="filepath",
                    label="Record your symptoms"
                )
            
            with gr.Column():
                gr.HTML('<div class="section-header">Medical Image</div>')
                image_input = gr.Image(
                    type="filepath",
                    label="Upload medical image"
                )
        
        analyze_btn = gr.Button(
            "Analyze",
            variant="primary",
            elem_classes="analyze-button"
        )
    
    # MINIMAL: Results section
    with gr.Group(elem_classes="results-panel"):
        with gr.Row():
            with gr.Column():
                gr.HTML('<div class="section-header">Transcription</div>')
                speech_output = gr.Textbox(
                    label="Voice to Text",
                    lines=3,
                    max_lines=5
                )
            
            with gr.Column():
                gr.HTML('<div class="section-header">Assessment</div>')
                doctor_output = gr.Textbox(
                    label="Medical Analysis",
                    lines=4,
                    max_lines=6
                )
        
        with gr.Row():
            with gr.Column():
                gr.HTML('<div class="section-header">Audio Response</div>')
                audio_output = gr.Audio(label="Voice Response")
    
    # PRESERVED: Event handler with same functionality
    analyze_btn.click(
        fn=process_inputs,
        inputs=[audio_input, image_input],
        outputs=[speech_output, doctor_output, audio_output]
    )

# MINIMAL: Enhanced interface option
with gr.Blocks(
    theme=gr.themes.Default(
        primary_hue="blue",
        secondary_hue="slate",
        neutral_hue="slate"
    ),
    css=minimal_css,
    title="TrueSkin Enhanced (Demo)"
) as iface_enhanced:
    
    gr.HTML('<div class="main-title">TrueSkin Enhanced (Demo)</div>')
    
    with gr.Group(elem_classes="consultation-panel"):
        with gr.Row():
            with gr.Column():
                audio_enhanced = gr.Audio(
                    sources=["microphone"],
                    type="filepath",
                    label="Voice input"
                )
            
            with gr.Column():
                image_enhanced = gr.Image(
                    type="filepath",
                    label="Medical image"
                )
        
        enhanced_btn = gr.Button(
            "Enhanced Analysis",
            variant="primary",
            elem_classes="analyze-button"
        )
    
    with gr.Group(elem_classes="results-panel"):
        with gr.Row():
            with gr.Column():
                speech_enhanced = gr.Textbox(
                    label="Transcription",
                    lines=3
                )
            
            with gr.Column():
                doctor_enhanced = gr.Textbox(
                    label="Medical Assessment",
                    lines=4
                )
            
            with gr.Column():
                audio_enhanced_output = gr.Audio(label="Voice Response")
    
    enhanced_btn.click(
        fn=process_inputs_enhanced,
        inputs=[audio_enhanced, image_enhanced],
        outputs=[speech_enhanced, doctor_enhanced, audio_enhanced_output]
    )

# PRESERVED: Launch configuration
if __name__ == "__main__":
    # Launch minimal professional interface
    iface.launch(debug=True, share=False, server_name="127.0.0.1", server_port=7860)
    
    # OPTION: Uncomment to launch enhanced interface instead
    # iface_enhanced.launch(debug=True, share=False, server_name="127.0.0.1", server_port=7861)

#http://127.0.0.1:7860
