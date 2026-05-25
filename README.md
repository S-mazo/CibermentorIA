# CiberMentorIA — Telegram Bot de Ciberseguridad

<p align="center">
  <img src="https://img.shields.io/badge/n8n-v1.0+-blue?style=for-the-badge&logo=n8n&logoColor=white" alt="n8n">
  <img src="https://img.shields.io/badge/Node.js-18%2B-339933?style=for-the-badge&logo=node.js&logoColor=white" alt="Node.js">
  <img src="https://img.shields.io/badge/Gemini-4%2031B-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white" alt="Gemini">
  <img src="https://img.shields.io/badge/Telegram-Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram">
  <img src="https://img.shields.io/badge/Discord-Bot-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Discord">
  <img src="https://img.shields.io/badge/ngrok-Tunnel-1F1E37?style=for-the-badge&logo=ngrok&logoColor=white" alt="ngrok">
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="License">
</p>

Bot educativo de Telegram que enseña ciberseguridad mediante retos interactivos, usando **Google Gemini** como motor de IA. Cada conversación se loguea automáticamente en un canal privado de Discord.

![Workflow](img/Workflow.png)

---

## Requisitos

- [Node.js](https://nodejs.org/) v18 o superior
- Una cuenta de **Telegram**
- Una cuenta de **Google** (para Gemini API)
- Un servidor de **Discord** donde tengas permisos para crear canales
- [ngrok](https://ngrok.com/download) o [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/) (para exponer n8n a internet)

---

## 1. Instalar n8n

```bash
npm install -g n8n
```

Inicia n8n:

```bash
n8n start
```

Abre `http://localhost:5678` en tu navegador.

---

## 2. Exponer n8n con ngrok (obligatorio)

El **Telegram Trigger** necesita una URL pública para recibir los mensajes del bot. Como n8n corre en `localhost`, necesitas un túnel.

### Opción A — ngrok (recomendado)

1. Descarga ngrok desde [ngrok.com/download](https://ngrok.com/download) y extrae el ejecutable.
2. Regístrate gratis y autentica tu token:
   ```bash
   ngrok config add-authtoken TU_TOKEN
   ```
3. Abre una **nueva terminal** y expón n8n:
   ```bash
   ngrok http 5678
   ```
4. ngrok mostrará una URL similar a:
   ```
   Forwarding  https://abc-def-ghi.ngrok-free.dev → http://localhost:5678
   ```
5. Copia esa URL (`https://abc-def-ghi.ngrok-free.dev`).

### Opción B — Cloudflare Tunnel

Si prefieres Cloudflare, instala `cloudflared` y ejecuta:

```bash
cloudflared tunnel --url http://localhost:5678
```

> Ambos métodos mantienen el túnel activo mientras la terminal esté abierta. No la cierres.

### Configurar WEBHOOK_URL en n8n

Para que los webhooks de Telegram apunten a tu dominio público, configura esta variable de entorno antes de iniciar n8n:

```bash
export WEBHOOK_URL=https://abc-def-ghi.ngrok-free.dev  # Linux / macOS
# o en PowerShell (Windows):
# $env:WEBHOOK_URL="https://abc-def-ghi.ngrok-free.dev"

n8n start
```

> ⚠️ Reemplaza `https://abc-def-ghi.ngrok-free.dev` con la URL que te dio ngrok.

---

## 3. Obtener credenciales

### 3.1 Telegram Bot Token

1. Abre Telegram y busca [@BotFather](https://t.me/botfather).
2. Envía `/newbot` y sigue las instrucciones.
3. BotFather te dará un **token** (ej: `7234567890:AAHdqTcvCH1vGWJxfSeOfS-p1Example`).
4. Guarda el token, lo necesitarás en n8n.

### 3.2 Google Gemini API Key

1. Ve a [Google AI Studio](https://aistudio.google.com/apikey).
2. Haz clic en **"Get API key"** → **"Create API key"**.
3. Copia la clave generada.

### 3.3 Discord Bot Token

1. Ve al [Portal de Desarrolladores de Discord](https://discord.com/developers/applications).
2. Clic en **"New Application"**, ponle nombre (ej: "CiberMentorIA Bot") y créala.
3. Ve a la pestaña **"Bot"** → **"Add Bot"** → **"Reset Token"** y copia el token.
4. En la misma sección **Bot**, activa los siguientes **Privileged Gateway Intents**:
   - `MESSAGE CONTENT INTENT`
   - `SERVER MEMBERS INTENT`
5. Ve a la pestaña **"OAuth2"** → **"URL Generator"**:
   - **Scopes**: marca `bot`
   - **Bot Permissions**: marca `Manage Channels`, `Send Messages`, `Read Message History`, `View Channels`
6. Copia la URL generada, pégala en el navegador e invita el bot a tu servidor de Discord.
7. Crea una **categoría** en tu servidor llamada `Logs del bot` (el bot creará un canal por cada usuario dentro de esa categoría).

---

## 4. Importar el workflow

1. En n8n, ve a **Workflows** → **Add Workflow**.
2. Clic en **"Import from File"** y selecciona `CibermentorIA telegram bot.json`.
3. Verás el flujo completo:

```
Telegram Trigger → AI Agent → Send Telegram → Get Discord Channels → Code → If
                                                                          ├── Sí → Send Message (canal existente)
                                                                          └── No → Create Channel → Send Message (canal nuevo)
```

---

## 5. Configurar credenciales en n8n

El workflow tiene 3 nodos que requieren credenciales. En cada uno debes crear o seleccionar la cuenta correspondiente:

### Telegram
- Haz clic en **Telegram Trigger** y en **"Create New"** en el campo de credenciales.
- Pegas tu **Bot Token** de Telegram.
- Dale un nombre (ej: "Telegram Bot") y guarda.

### Google Gemini
- Haz clic en **Google Gemini Chat Model** y en **"Create New"**.
- Pegas tu **Google API Key**.
- Dale un nombre (ej: "Google Gemini") y guarda.

### Discord Bot
- Haz clic en cualquier nodo **Discord** y en **"Create New"**.
- Pegas tu **Discord Bot Token**.
- Dale un nombre (ej: "Discord Bot") y guarda.
- Repite en todos los nodos Discord (hay 3: *Create a channel*, *Send a message*, *Get many channels*, *Send Message to new channel*).

> 💡 Si ya creada la credencial Discord una vez, en los demás nodos solo selecciona la misma cuenta del desplegable.

---

## 6. Ajustar IDs de Discord (opcional)

Si tu servidor no es el mismo que el del export original, edita los siguientes nodos:

- **Get many channels**: en `guildId`, selecciona tu servidor.
- **Create a channel**: en `guildId` selecciona tu servidor y en `categoryId` selecciona la categoría **"Logs del bot"**.
- **Send a message** y **Send Message to new channel**: en `guildId` selecciona tu servidor.

---

## 7. Activar el workflow

1. Clic en el botón **"Active"** (switch en la parte superior).
2. Envía `/start` a tu bot de Telegram.
3. ¡El bot responde y crea un canal en Discord con los logs!

---

## Logs en Discord

Por cada usuario que interactúa, el bot crea un canal con el formato `nombre-id` dentro de la categoría **Logs del bot**. Allí se registran todas las interacciones:

![Ejemplo Logs](img/ejemplo.png)

Cada mensaje contiene dos embeds:
- **Usuario:** texto original del usuario
- **Bot:** respuesta generada por Gemini

---

## Estructura del workflow

| Nodo | Función |
|---|---|
| Telegram Trigger | Escucha mensajes entrantes |
| AI Agent | Orquesta la conversación con IA |
| Google Gemini Chat Model | Modelo de lenguaje (Gemma 4 31B) |
| Simple Memory | Memoria por sesión (nombre_id) |
| Send a text message | Responde al usuario en Telegram |
| Get many channels | Lista canales de Discord |
| Code in JavaScript | Normaliza nombre, busca canal, arma datos |
| If | ¿El canal ya existe? |
| Create a channel | Crea canal nuevo en Discord |
| Send a message / Send Message to new channel | Envía logs al canal correspondiente |

---

## Solución de problemas

**El bot no responde en Telegram**
→ Verifica que el webhook esté configurado (n8n lo configura automáticamente al activar).

**Error "Guild not found" en Discord**
→ Asegúrate de haber invitado el bot al servidor con los permisos correctos.

**Error de API Key en Gemini**
→ Confirma que la API Key sea de **Google AI Studio** (no de Google Cloud).

**El webhook de Telegram no se configura**
→ Asegúrate de haber iniciado n8n con `WEBHOOK_URL` apuntando a tu túnel de ngrok. Sin esa variable, Telegram no puede alcanzar tu n8n local.
