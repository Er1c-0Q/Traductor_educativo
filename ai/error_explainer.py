import os
import google.generativeai as genai

def explain_error(error_msg, code):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return "Error: No se encontró la clave API de Gemini (GEMINI_API_KEY)."
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    prompt = f"""
    Eres un profesor experto en programación.
    Explica este error de programación de forma sencilla para un estudiante principiante.
    
    Código del estudiante:
    {code}
    
    Error detectado:
    {error_msg}
    
    Da una explicación amigable, indica por qué ocurrió y cómo solucionarlo.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error al contactar a Gemini: {str(e)}"
