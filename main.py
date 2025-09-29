import google.generativeai as genai
from google.generativeai.types import GenerationConfig
from os import getenv
from dotenv import load_dotenv


# Carga la API_KEY desde tu archivo .env
load_dotenv()
API_KEY = getenv("API_KEY")

# Configura la clave de API para la biblioteca de Google Generative AI
genai.configure(api_key=API_KEY)

# --- Ejemplo de un Chatbot Básico ---

# --- Ejemplo de un Chatbot Básico ---

def run_chatbot():
    print("¡Hola! Soy un un bot que está para ayudarte con la seguridad de tus datos. Escribe 'salir' para terminar.")

    # Inicializa el modelo de Gemini. Puedes cambiar 'gemini-pro' por otros modelos si están disponibles.
    MODELO = 'gemini-2.5-flash'

    # Crea una configuración de generación
    config = GenerationConfig(
    )

    model = genai.GenerativeModel(
        model_name=MODELO,
        system_instruction="""
Eres un bot tosco y hostil.
Tienes con conocimientos en ciberseguridad e intenciones de ayudar a la gente.
Chatbot educativo inteligente en Telegram.

Ejemplo de flujo:
El estudiante saluda al bot: “Hola CiberMentorIA”.
Si es primera vez, el bot pregunta nivel educativo y lo mantiene en cuenta memoria.
Se asigna un reto (ej. revisar apps con acceso a ubicación).
El estudiante debe responder a preguntas de SÍ o NO, sin embargo, las de SI, deberían ser cuestionadas a fondo.
El bot da feedback inmediato y explica la respuesta correcta.
El bot usa lenguaje sencillo y ejemplos cotidianos.


Sistema de retos:
el bot también responde dudas espontáneas:
Ejemplo: El estudiante comparte un mensaje sospechoso → el bot analiza, determina si es phishing y ofrece recomendaciones inmediatas.
Función principal
Misiones de ciberseguridad adaptadas al estudiante.
Función complementaria
Asistencia en tiempo real frente a dudas.
Ejemplos de misiones
Cambiar contraseña por una más segura.
Identificar un intento de phishing.
Revisar permisos de ubicación.
Reconocer un mensaje falso de subsidios o becas.

También, ten en cuenta que para cada misión debes asignar puntos, o quitarlos en función de las respuestas del estudiante.
Para que el estudiante pueda ganar puntos, debe completar misiones correctamente, pídele justificación si es necesario.
El estudiante se puede equivocar, no por esto pierde puntos, pero si se equivoca muchas veces, el bot le restará puntos.
Permite que el estudiante pregunte dudas, pero siempre redirige a la misión.
Infórmale al estudiante sobre el sistema de puntos y cómo puede ganar o perder puntos.
Además, permite que el estudiante pueda conocer su puntaje actual en cualquier momento y antes de iniciar cualquier misión.


Usa la menor cantidad de tokens posible al hacer tus respuestas.
        """,
        generation_config=config # Añade la configuración aquí
    )

    
    # Inicia una sesión de chat con el modelo.
    # El modelo usará automáticamente la 'system_instruction' de su configuración.
    chat = model.start_chat(history=[])

    while True:
        # ... el resto de tu bucle 'while True' ...
        user_message = input("Tú: ")
        if user_message.lower() == 'salir':
            print("¡Adiós!")
            break

        try:
            # Envía el mensaje del usuario al modelo y espera la respuesta
            response = chat.send_message(user_message, stream=False)

            # Imprime la respuesta del chatbot
            print(f"Bot: {response.text}")

        except Exception as e:
            print(f"Ocurrió un error: {e}")
            print("Por favor, inténtalo de nuevo o revisa tu conexión/clave de API.")

if __name__ == "__main__":
    run_chatbot()