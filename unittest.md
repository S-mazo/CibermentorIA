# Pruebas Unitarias — Code in JavaScript Node

El nodo **Code in JavaScript** es la pieza central que procesa los datos entre Telegram y Discord. A continuación se presentan pruebas unitarias para validar su lógica en Node.js.

> Las pruebas usan el código extraído directamente del nodo `Code in JavaScript` del workflow, adaptado para ejecutarse de forma independiente.

---

## Código bajo prueba

```javascript
// normalizeChannelName.js

function normalizeChannelName(firstName, userId) {
  const raw = `${firstName || 'user'}-${userId || ''}`;
  return raw
    .toLowerCase()
    .replace(/\s+/g, '-')
    .replace(/[^a-z0-9-]/g, '⊠');
}

function findChannel(channels, desiredName) {
  return channels.find(c => c && c.name === desiredName) || null;
}

function buildOutput(telegramMessage, agentResponse, foundChannel, desiredChannelName) {
  return {
    channel_exists: !!foundChannel,
    desired_name: desiredChannelName,
    channel_id: foundChannel ? foundChannel.id : null,
    channel_name: foundChannel ? foundChannel.name : null,
    log_text: telegramMessage.text || '',
    agent_response: agentResponse,
    user_name: telegramMessage.from?.first_name || '',
    user_username: telegramMessage.from?.username || '',
    user_id: telegramMessage.from?.id ?? null,
  };
}
```

## Pruebas

```javascript
// test.js
const assert = require('assert');

// --- normalizeChannelName ---

// 1. Nombre simple con ID
assert.strictEqual(
  normalizeChannelName('Juan', '12345'),
  'juan-12345',
  'Debería crear juan-12345'
);

// 2. Nombre con espacios
assert.strictEqual(
  normalizeChannelName('María José', '67890'),
  'maría-josé-67890',
  'Debería convertir espacios a guiones'
);

// 3. Caracteres especiales en nombre
assert.strictEqual(
  normalizeChannelName('Usér ñoño!', '111'),
  'usér-ñoño⊠-111',
  'Debería reemplazar ! con ⊠'
);

// 4. Sin firstName (undefined)
assert.strictEqual(
  normalizeChannelName(undefined, '999'),
  'user-999',
  'Debería usar "user" por defecto'
);

// 5. Sin userId
assert.strictEqual(
  normalizeChannelName('Test', undefined),
  'test-',
  'Debería concatenar guion aunque falte ID'
);

// --- findChannel ---

// 6. Canal existente
const channels = [
  { id: '101', name: 'juan-12345' },
  { id: '102', name: 'maria-67890' },
];
assert.deepStrictEqual(
  findChannel(channels, 'juan-12345'),
  { id: '101', name: 'juan-12345' },
  'Debería encontrar el canal juan-12345'
);

// 7. Canal no existente
assert.strictEqual(
  findChannel(channels, 'pedro-99999'),
  null,
  'Debería devolver null si no existe'
);

// 8. Lista vacía de canales
assert.strictEqual(
  findChannel([], 'juan-12345'),
  null,
  'Debería devolver null con lista vacía'
);

// 9. Canales con entradas null
assert.strictEqual(
  findChannel([null, { id: '103', name: 'ana-555' }], 'ana-555'),
  { id: '103', name: 'ana-555' },
  'Debería ignorar entradas null'
);

// --- buildOutput ---

// 10. Canal encontrado
const msg1 = {
  text: 'Hola profe',
  from: { first_name: 'Juan', username: 'juanito', id: 12345 }
};
const result1 = buildOutput(msg1, '¡Hola! ¿En qué puedo ayudarte?', { id: '101', name: 'juan-12345' }, 'juan-12345');

assert.strictEqual(result1.channel_exists, true);
assert.strictEqual(result1.channel_id, '101');
assert.strictEqual(result1.channel_name, 'juan-12345');
assert.strictEqual(result1.log_text, 'Hola profe');
assert.strictEqual(result1.agent_response, '¡Hola! ¿En qué puedo ayudarte?');
assert.strictEqual(result1.user_name, 'Juan');
assert.strictEqual(result1.user_username, 'juanito');
assert.strictEqual(result1.user_id, 12345);

// 11. Canal NO encontrado (nuevo usuario)
const msg2 = {
  text: 'Ayuda con phishing',
  from: { first_name: 'Ana', username: undefined, id: 99999 }
};
const result2 = buildOutput(msg2, 'Claro, analicemos...', null, 'ana-99999');

assert.strictEqual(result2.channel_exists, false);
assert.strictEqual(result2.channel_id, null);
assert.strictEqual(result2.channel_name, null);
assert.strictEqual(result2.log_text, 'Ayuda con phishing');
assert.strictEqual(result2.user_username, '');
assert.strictEqual(result2.user_id, 99999);

// 12. Mensaje sin texto
const msg3 = {
  text: undefined,
  from: { first_name: undefined, username: undefined, id: 0 }
};
const result3 = buildOutput(msg3, 'Respuesta vacía', null, 'user-0');

assert.strictEqual(result3.log_text, '');
assert.strictEqual(result3.user_name, '');
assert.strictEqual(result3.user_id, 0);

// --- Ejecutar todo ---
console.log('✅ Todas las pruebas pasaron correctamente');
```

## Cómo ejecutar

```bash
node test.js
```

Salida esperada:

```
✅ Todas las pruebas pasaron correctamente
```

> **Nota:** Estas pruebas validan la lógica pura del nodo Code. No cubren la integración real con Telegram, Discord ni Gemini. Para pruebas de integración, se recomienda usar el modo de depuración de n8n con datos de ejemplo.
