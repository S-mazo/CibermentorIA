Bot: ¡Hola! Estoy muy bien, gracias. Me parece una excelente idea crear un bot de Telegram con esa funcionalidad. Es un proyecto divertido y muy útil.

Vamos a construir un bot de Telegram en Python que detecte audios, los convierta a texto y responda al usuario.

Para lograr esto, necesitaremos las siguientes librerías de Python:

1.  **`python-telegram-bot`**: La librería oficial y más popular para interactuar con la API de Telegram.
2.  **`SpeechRecognition`**: Una librería que facilita el uso de varias APIs y motores de reconocimiento de voz, incluyendo el de Google (que usaremos aquí por su facilidad de uso y buen rendimiento para español).
3.  **`pydub`**: Para manejar y convertir formatos de audio. Los audios de Telegram a menudo vienen en formato `.ogg`, y `SpeechRecognition` generalmente prefiere `.wav`.

Además, `pydub` necesita un programa externo llamado **FFmpeg** para funcionar correctamente con muchos formatos de audio. Asegúrate de tenerlo instalado en tu sistema.

---

### **Paso 1: Instalación de Dependencias**

Primero, instala las librerías de Python:

```bash
pip install python-telegram-bot SpeechRecognition pydub
```

Y asegúrate de tener **FFmpeg** instalado en tu sistema.

*   **En Windows:** Puedes descargarlo desde [ffmpeg.org](https://ffmpeg.org/download.html) y añadirlo a tu PATH del sistema.
*   **En macOS (con Homebrew):** `brew install ffmpeg`
*   **En Linux (ej. Ubuntu/Debian):** `sudo apt update && sudo apt install ffmpeg`

---

### **Paso 2: Obtener tu Token de Bot de Telegram**

Si aún no tienes un bot, sigue estos pasos:

1.  Abre Telegram y busca a **@BotFather**.
2.  Inicia un chat con él y envía `/newbot`.
3.  Sigue las instrucciones para darle un nombre y un nombre de usuario a tu bot.
4.  BotFather te dará un **token de API**. Guárdalo bien, ya que es crucial para que tu script se conecte a tu bot. Se verá algo como `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`.

---

### **Paso 3: El Código del Bot**

Aquí tienes el código completo. Lo he comentado extensamente para que entiendas cada parte.

```python
import logging
import os
import speech_recognition as sr
from pydub import AudioSegment
from telegram import Update
from telegram.ext import Updater, CommandHandler, MessageHandler, filters

# Habilitar logging para ver mensajes de depuración
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- Configuración ---
# ¡IMPORTANTE! Reemplaza 'TU_BOT_TOKEN_AQUI' con el token que te dio BotFather
TOKEN = "TU_BOT_TOKEN_AQUI"

# --- Comandos del Bot ---

def start(update: Update, context):
    """Maneja el comando /start."""
    user = update.effective_user
    update.message.reply_html(
        f"¡Hola, {user.mention_html()}! 👋\n"
        "Envíame un mensaje de voz o un archivo de audio y lo convertiré a texto."
    )

def help_command(update: Update, context):
    """Maneja el comando /help."""
    update.message.reply_text(
        "Este bot convierte tus audios a texto.\n"
        "Simplemente envíame un mensaje de voz o un archivo de audio."
    )

# --- Manejo de Audios ---

def handle_audio(update: Update, context):
    """Maneja los mensajes de voz y archivos de audio."""
    message = update.message
    chat_id = message.chat_id

    # Informar al usuario que el procesamiento ha comenzado
    message.reply_text("Procesando tu audio, por favor espera...")

    # Identificar si es un mensaje de voz o un archivo de audio
    file_id = None
    if message.voice:
        file_id = message.voice.file_id
        logger.info(f"Recibido mensaje de voz (file_id: {file_id})")
    elif message.audio:
        file_id = message.audio.file_id
        logger.info(f"Recibido archivo de audio (file_id: {file_id})")
    else:
        # Esto no debería pasar si el filtro funciona correctamente, pero es una buena práctica
        message.reply_text("No pude encontrar el archivo de audio.")
        return

    # Descargar el archivo
    try:
        # Obtener el objeto File de Telegram
        bot_file = context.bot.get_file(file_id)

        # Guardar el archivo temporalmente
        downloaded_file_path = f"temp_audio_{file_id}.ogg" # Asumimos ogg por defecto o lo más común
        bot_file.download(downloaded_file_path)
        logger.info(f"Archivo descargado a: {downloaded_file_path}")

    except Exception as e:
        logger.error(f"Error al descargar el archivo de audio: {e}")
        message.reply_text("Lo siento, hubo un error al descargar tu audio. Inténtalo de nuevo.")
        # Asegurarse de limpiar archivos temporales si la descarga falla
        if os.path.exists(downloaded_file_path):
            os.remove(downloaded_file_path)
        return

    # Convertir a WAV para SpeechRecognition
    wav_file_path = f"temp_audio_{file_id}.wav"
    try:
        # pydub es inteligente y detecta el formato de entrada
        audio = AudioSegment.from_file(downloaded_file_path)
        audio.export(wav_file_path, format="wav")
        logger.info(f"Audio convertido a WAV: {wav_file_path}")
    except Exception as e:
        logger.error(f"Error al convertir el audio a WAV (asegúrate de que FFmpeg está instalado y en tu PATH): {e}")
        message.reply_text(
            "Lo siento, hubo un error al convertir el audio. "
            "Asegúrate de que FFmpeg esté instalado correctamente en tu sistema."
        )
        # Limpiar archivos temporales
        if os.path.exists(downloaded_file_path):
            os.remove(downloaded_file_path)
        return
    finally:
        # Limpiar el archivo descargado original inmediatamente después de la conversión
        if os.path.exists(downloaded_file_path):
            os.remove(downloaded_file_path)

    # Realizar el reconocimiento de voz
    recognizer = sr.Recognizer()
    text_result = "No se pudo transcribir el audio."

    try:
        with sr.AudioFile(wav_file_path) as source:
            audio_data = recognizer.record(source)  # Leer todo el archivo de audio

            # Usar la API de Google Web Speech Recognition (gratuita, con límites)
            # Puedes especificar el idioma para mejor precisión
            text_result = recognizer.recognize_google(audio_data, language="es-ES")
            logger.info(f"Texto reconocido: {text_result}")
            message.reply_html(f"<b>Texto del audio:</b>\n<pre>{text_result}</pre>")

    except sr.UnknownValueError:
        text_result = "No pude entender el audio. ¿Quizás el audio no era claro o no contenía voz?"
        logger.warning(f"Audio no inteligible para el reconocimiento de voz.")
        message.reply_text(text_result)
    except sr.RequestError as e:
        text_result = (
            f"No pude solicitar resultados del servicio de Google Speech Recognition; "
            f"asegúrate de tener conexión a internet o quizás se excedió el límite de la API gratuita. Error: {e}"
        )
        logger.error(f"Error en la solicitud a Google Speech Recognition: {e}")
        message.reply_text(text_result)
    except Exception as e:
        text_result = f"Ocurrió un error inesperado al procesar el audio: {e}"
        logger.error(f"Error inesperado durante el reconocimiento de voz: {e}")
        message.reply_text(text_result)
    finally:
        # Limpiar el archivo WAV convertido después de su uso
        if os.path.exists(wav_file_path):
            os.remove(wav_file_path)
            logger.info(f"Archivo WAV temporal eliminado: {wav_file_path}")

# --- Función Principal del Bot ---

def main():
    """Función principal para iniciar el bot."""
    # Crea el Updater y pasa el token de tu bot.
    updater = Updater(TOKEN, use_context=True)

    # Obtén el dispatcher para registrar los handlers
    dispatcher = updater.dispatcher

    # Registra los handlers de comandos
    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("help", help_command))

    # Registra el MessageHandler para mensajes de voz y audio
    # filters.VOICE para notas de voz
    # filters.AUDIO para archivos de audio adjuntos
    dispatcher.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, handle_audio))

    # Inicia el bot
    logger.info("Bot iniciado. ¡Presiona Ctrl+C para detenerlo!")
    updater.start_polling() # Empieza a buscar actualizaciones de Telegram

    # Ejecuta el bot hasta que presiones Ctrl-C o el proceso reciba una señal
    updater.idle()

if __name__ == '__main__':
    main()
```

---

### **Paso 4: Ejecutar el Bot**

1.  Guarda el código anterior como un archivo `.py` (ej. `my_telegram_bot.py`).
2.  **¡IMPORTANTE!** Reemplaza `'TU_BOT_TOKEN_AQUI'` con el token real que te dio BotFather.
3.  Abre tu terminal o símbolo del sistema.
4.  Navega hasta el directorio donde guardaste el archivo.
5.  Ejecuta el script:

    ```bash
    python my_telegram_bot.py
    ```

Si todo está configurado correctamente, verás mensajes en tu terminal indicando que el bot ha sido iniciado.

---


### **Paso 5: Probar el Bot en Telegram**

1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
4.  El bot debería responder con el texto reconocido del audio.

---

### **Consideraciones Adicionales y Mejoras:**

*   **Límites de la API de Google Speech Recognition:** La API web gratuita de Google es excelente para pruebas y usos ligeros, pero tiene límites de uso. Para un uso más intensivo o comercial, deberías considerar usar una API de pago (como Google Cloud Speech-to-Text, AWS Transcribe, Azure Speech, etc.) o un motor de STT local (como Whisper de OpenAI, con modelos grandes puede ser muy preciso).
*   **Manejo de Errores:** He incluido manejo de errores básico, pero siempre se puede mejorar para hacer el bot más robusto.
*   **Feedback al Usuario:** El bot ya informa al usuario que está procesando, lo cual es bueno. Podrías añadir más mensajes si el audio es muy largo o el procesamiento toma mucho tiempo.
*   **Archivos Temporales:** El bot crea archivos temporales (`.ogg` y `.wav`) y los elimina. Es crucial que la limpieza de estos archivos se realice correctamente para evitar llenar el disco.
*   **Multilenguaje:** `SpeechRecognition` permite especificar otros idiomas. Si quisieras que el bot reconociera otros idiomas, podrías añadir un comando para que el usuario elija el idioma, o intentar autodetectarlo (más complejo).
*   **Despliegue:** Para que el bot esté en línea 24/7, necesitarías desplegarlo en un servidor (como Heroku, PythonAnywhere, AWS, Google Cloud, etc.) en lugar de ejecutarlo en tu computadora personal.

¡Espero que este código te sea de gran ayuda para tu bot de Telegram! Si tienes alguna pregunta o encuentras algún problema, no dudes en preguntar.

### **Paso 5: Probar el Bot en Telegram**

1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
4.  El bot debería responder con el texto reconocido del audio.

---

### **Consideraciones Adicionales y Mejoras:**

*   **Límites de la API de Google Speech Recognition:** La API web gratuita de Google es excelente para pruebas y usos ligeros, pero tiene límites de uso. Para un uso más intensivo o comercial, deberías considerar usar una API de pago (como Google Cloud Speech-to-Text, AWS Transcribe, Azure Speech, etc.) o un motor de STT local (como Whisper de OpenAI, con modelos grandes puede ser muy preciso).
*   **Manejo de Errores:** He incluido manejo de errores básico, pero siempre se puede mejorar para hacer el bot más robusto.
*   **Feedback al Usuario:** El bot ya informa al usuario que está procesando, lo cual es bueno. Podrías añadir más mensajes si el audio es muy largo o el procesamiento toma mucho tiempo.
*   **Archivos Temporales:** El bot crea archivos temporales (`.ogg` y `.wav`) y los elimina. Es crucial que la limpieza de estos archivos se realice correctamente para evitar llenar el disco.
*   **Multilenguaje:** `SpeechRecognition` permite especificar otros idiomas. Si quisieras que el bot reconociera otros idiomas, podrías añadir un comando para que el usuario elija el idioma, o intentar autodetectarlo (más complejo).
*   **Despliegue:** Para que el bot esté en línea 24/7, necesitarías desplegarlo en un servidor (como Heroku, PythonAnywhere, AWS, Google Cloud, etc.) en lugar de ejecutarlo en tu computadora personal.


### **Paso 5: Probar el Bot en Telegram**

1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
4.  El bot debería responder con el texto reconocido del audio.

---

### **Consideraciones Adicionales y Mejoras:**

*   **Límites de la API de Google Speech Recognition:** La API web gratuita de Google es excelente para pruebas y usos ligeros, pero tiene límites de uso. Para un uso más intensivo o comercial, deberías considerar usar una API de pago (como Google Cloud Speech-to-Text, AWS Transcribe, Azure Speech, etc.) o un motor de STT local (como Whisper de OpenAI, con modelos grandes puede ser muy preciso).
*   **Manejo de Errores:** He incluido manejo de errores básico, pero siempre se puede mejorar para hacer el bot más robusto.
*   **Feedback al Usuario:** El bot ya informa al usuario que está procesando, lo cual es bueno. Podrías añadir más mensajes si el audio es muy largo o el procesamiento toma mucho tiempo.
*   **Archivos Temporales:** El bot crea archivos temporales (`.ogg` y `.wav`) y los elimina. Es crucial que la limpieza de estos archivos se realice correctamente para evitar llenar el disco.
*   **Multilenguaje:** `SpeechRecognition` permite especificar otros idiomas. Si quisieras que el bot reconociera otros idiomas, podrías añadir un comando para que el usuario elija el idioma, o intentar autodetectarlo (más complejo).
*   **Despliegue:** Para que el bot esté en línea 24/7, necesitarías desplegarlo en un servidor (como Heroku, PythonAnywhere, AWS, Google Cloud, etc.) en lugar de ejecutarlo en tu computadora personal.

### **Paso 5: Probar el Bot en Telegram**

1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
4.  El bot debería responder con el texto reconocido del audio.

---

### **Consideraciones Adicionales y Mejoras:**

*   **Límites de la API de Google Speech Recognition:** La API web gratuita de Google es excelente para pruebas y usos ligeros, pero tiene límites de uso. Para un uso más intensivo o comercial, deberías considerar usar una API de pago (como Google Cloud Speech-to-Text, AWS Transcribe, Azure Speech, etc.) o un motor de STT local (como Whisper de OpenAI, con modelos grandes puede ser muy preciso).
*   **Manejo de Errores:** He incluido manejo de errores básico, pero siempre se puede mejorar para hacer el bot más robusto.
*   **Feedback al Usuario:** El bot ya informa al usuario que está procesando, lo cual es bueno. Podrías añadir más mensajes si el audio es muy largo o el procesamiento toma mucho tiempo.
*   **Archivos Temporales:** El bot crea archivos temporales (`.ogg` y `.wav`) y los elimina. Es crucial que la limpieza de estos archivos se realice correctamente para evitar llenar el disco.

### **Paso 5: Probar el Bot en Telegram**

1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
4.  El bot debería responder con el texto reconocido del audio.

---

### **Consideraciones Adicionales y Mejoras:**

*   **Límites de la API de Google Speech Recognition:** La API web gratuita de Google es excelente para pruebas y usos ligeros, pero tiene límites de uso. Para un uso más intensivo o comercial, deberías considerar usar un

### **Paso 5: Probar el Bot en Telegram**

1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
4.  El bot debería responder con el texto reconocido del audio.

---

### **Consideraciones Adicionales y Mejoras:**


### **Paso 5: Probar el Bot en Telegram**

1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
4.  El bot debería responder con el texto reconocido del audio.


### **Paso 5: Probar el Bot en Telegram**

1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
### **Paso 5: Probar el Bot en Telegram**

1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
1.  Abre Telegram y busca a tu bot por el nombre de usuario que le diste.
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
4.  El bot debería responder con el texto reconocido del audio.

---
2.  Inicia un chat con él y envía el comando `/start`.
3.  Graba un mensaje de voz o adjunta un archivo de audio y envíaselo al bot.
4.  El bot debería responder con el texto reconocido del audio.

---
4.  El bot debería responder con el texto reconocido del audio.

---

### **Consideraciones Adicionales y Mejoras:**

---

### **Consideraciones Adicionales y Mejoras:**

*   **Límites de la API de Google Speech Recognition:** La API web gratuita de Google es excelente para pruebas y usos ligeros, pero tiene límites de uso. Para un uso más intensivo o comercial, deberías considerar usar un

### **Consideraciones Adicionales y Mejoras:**

*   **Límites de la API de Google Speech Recognition:** La API web gratuita de Google es excelente para pruebas y usos ligeros, pero tiene límites de uso. Para un uso más intensivo o comercial, deberías considerar usar una API de pago (como Google Cloud Speech-to-Text, AWS Transcribe, Azure Speech, etc.) o un motor de STT local (como Whisper de OpenAI, con modelos grandes puede ser muy preciso).

*   **Límites de la API de Google Speech Recognition:** La API web gratuita de Google es excelente para pruebas y usos ligeros, pero tiene límites de uso. Para un uso más intensivo o comercial, deberías considerar usar una API de pago (como Google Cloud Speech-to-Text, AWS Transcribe, Azure Speech, etc.) o un motor de STT local (como Whisper de OpenAI, con modelos grandes puede ser muy preciso).
*   **Manejo de Errores:** He incluido manejo de errores básico, pero siempre se puede mejorar para hacer el bot más robusto.
*   **Límites de la API de Google Speech Recognition:** La API web gratuita de Google es excelente para pruebas y usos ligeros, pero tiene límites de uso. Para un uso más intensivo o comercial, deberías considerar usar una API de pago (como Google Cloud Speech-to-Text, AWS Transcribe, Azure Speech, etc.) o un motor de STT local (como Whisper de OpenAI, con modelos grandes puede ser muy preciso).
*   **Manejo de Errores:** He incluido manejo de errores básico, pero siempre se puede mejorar para hacer el bot más robusto.
a API de pago (como Google Cloud Speech-to-Text, AWS Transcribe, Azure Speech, etc.) o un motor de STT local (como Whisper de OpenAI, con modelos grandes puede ser muy preciso).
*   **Manejo de Errores:** He incluido manejo de errores básico, pero siempre se puede mejorar para hacer el bot más robusto.
*   **Feedback al Usuario:** El bot ya informa al usuario que está procesando, lo cual es bueno. Podrías añadir más mensajes si el audio es muy largo o el procesamiento toma mucho tiempo.
*   **Manejo de Errores:** He incluido manejo de errores básico, pero siempre se puede mejorar para hacer el bot más robusto.
*   **Feedback al Usuario:** El bot ya informa al usuario que está procesando, lo cual es bueno. Podrías añadir más mensajes si el audio es muy largo o el procesamiento toma mucho tiempo.
*   **Feedback al Usuario:** El bot ya informa al usuario que está procesando, lo cual es bueno. Podrías añadir más mensajes si el audio es muy largo o el procesamiento toma mucho tiempo.
*   **Archivos Temporales:** El bot crea archivos temporales (`.ogg` y `.wav`) y los elimina. Es crucial que la limpieza de estos archivos se realice correctamente para evitar llenar el disco.
*   **Archivos Temporales:** El bot crea archivos temporales (`.ogg` y `.wav`) y los elimina. Es crucial que la limpieza de estos archivos se realice correctamente para evitar llenar el disco.
*   **Multilenguaje:** `SpeechRecognition` permite especificar otros idiomas. Si quisieras que el bot reconociera otros idiomas, podrías añadir un comando para que el usuario elija el idioma, o intentar autodetectarlo (más complejo).
*   **Despliegue:** Para que el bot esté en línea 24/7, necesitarías desplegarlo en un servidor (como Heroku, PythonAnywhere, AWS, Google Cloud, etc.) en lugar de ejecutarlo en tu computadora personal.

¡Espero que este código te sea de gran ayuda para tu bot de Telegram! Si tienes alguna pregunta o encuentras algún problema, no dudes en preguntar.