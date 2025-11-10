# 🚀 Virtual Try-On - Modo Lote (Batch Processing)

Procesamiento paralelo de 5 prendas contra una imagen de una persona usando archivos locales del servidor.

## 📋 Requisitos

1. Servidor backend corriendo (FastAPI)
2. Archivos de imágenes en la carpeta `backend/assets/`:
   - `child.jpg` - Imagen de la persona
   - `prenda_1.jpg` - Prenda 1
   - `prenda_2.jpg` - Prenda 2
   - `prenda_3.jpg` - Prenda 3
   - `prenda_4.jpg` - Prenda 4
   - `prenda_5.jpg` - Prenda 5

## 🎯 Cómo Usar

### 1. Preparar las Imágenes

Coloca tus imágenes en la carpeta `backend/assets/`:

```bash
cd backend
mkdir -p assets

# Copia tus imágenes a la carpeta assets
# Asegúrate de que tengan los nombres correctos:
# - child.jpg
# - prenda_1.jpg hasta prenda_5.jpg
```

### 2. Iniciar el Servidor

```bash
cd backend
uvicorn main:app --reload
```

El servidor debe mostrar algo como:
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 3. Abrir el Frontend de Lote

Abre el archivo `front/index_batch.html` en tu navegador:

```bash
# En macOS:
open front/index_batch.html

# En Linux:
xdg-open front/index_batch.html

# En Windows:
start front\index_batch.html
```

### 4. Procesar el Lote

1. Haz clic en el botón **"🎨 Ver cómo me veo con las poleras"**
2. Verás un contador regresivo de 5 segundos
3. Se mostrarán las 5 prendas originales en escala de grises
4. Mientras se procesan, verás mensajes animados
5. Conforme se completen, las prendas cambiarán a color y mostrarán el resultado
6. Haz clic en cualquier prenda lista para verla en grande

## 🔧 Arquitectura Técnica

### Backend

**Nuevo Endpoint:** `GET /generar-lote-estatico`

- Lee `child.jpg` y las 5 prendas desde `./assets/`
- Codifica todas las imágenes a Base64
- Ejecuta **5 llamadas paralelas** a Vertex AI usando `asyncio.gather` + `asyncio.to_thread`
- Usa `base_steps=32` para mayor velocidad
- Retorna JSON con los 5 resultados

**Respuesta Ejemplo:**
```json
{
  "success": true,
  "resultados": [
    {
      "prenda": "prenda_1.jpg",
      "imagen_generada": "base64_string...",
      "mimeType": "image/png",
      "success": true
    },
    ...
  ],
  "total": 5,
  "exitosos": 5,
  "fallidos": 0,
  "message": "Procesadas 5 de 5 prendas exitosamente"
}
```

### Frontend

**Características UX:**

1. **Cuenta Regresiva Inicial:** 5 segundos con mensajes divertidos
2. **Vista Previa:** Muestra las prendas originales en escala de grises mientras se procesan
3. **Spinners de Carga:** Cada prenda muestra un spinner mientras se procesa
4. **Actualización Progresiva:** Las prendas se muestran conforme van completándose
5. **Indicadores Visuales:**
   - 🟡 "⏳ Procesando..." - Mientras se genera
   - 🟢 "✅ ¡Listo!" - Cuando está lista (con animación de bounce)
   - 🔴 "❌ Error" - Si falló
6. **Interactividad:** Click en prenda lista para ver en modal ampliado
7. **Barra de Progreso:** Muestra el avance general

## ⏱️ Tiempos Estimados

- **Con `base_steps=32`**: ~30-40 segundos para las 5 prendas en paralelo
- **Sin paralelismo**: ~2-3 minutos (5 prendas x 30-40 seg cada una)

El procesamiento paralelo reduce el tiempo de espera aproximadamente **5 veces**.

## 🔍 Logs del Servidor

En la terminal donde corre uvicorn verás logs detallados:

```
============================================================
🚀 PROCESAMIENTO EN LOTE - Iniciando...
============================================================
✅ Todos los archivos encontrados
📖 Leyendo imagen de la persona: child.jpg
✅ Person image B64 length: 245678
📖 Leyendo 5 prendas...
  ✓ prenda_1.jpg: 123456 bytes
  ✓ prenda_2.jpg: 134567 bytes
  ✓ prenda_3.jpg: 145678 bytes
  ✓ prenda_4.jpg: 156789 bytes
  ✓ prenda_5.jpg: 167890 bytes
⏳ Iniciando procesamiento paralelo de 5 prendas...
   (Esto tomará aproximadamente 30-60 segundos)
🔄 Procesando prenda_1.jpg...
🔄 Procesando prenda_2.jpg...
🔄 Procesando prenda_3.jpg...
🔄 Procesando prenda_4.jpg...
🔄 Procesando prenda_5.jpg...
✅ prenda_2.jpg completada
✅ prenda_1.jpg completada
✅ prenda_4.jpg completada
✅ prenda_3.jpg completada
✅ prenda_5.jpg completada
============================================================
🎉 PROCESAMIENTO COMPLETO
   ✅ Exitosos: 5
   ❌ Fallidos: 0
============================================================
```

## 🐛 Solución de Problemas

### Error: "No se encuentra el archivo"

Verifica que existan todos los archivos en `backend/assets/`:
```bash
ls -la backend/assets/
```

Deberías ver:
```
child.jpg
prenda_1.jpg
prenda_2.jpg
prenda_3.jpg
prenda_4.jpg
prenda_5.jpg
```

### Las imágenes originales no se muestran

El frontend intenta acceder a las imágenes en `http://localhost:8000/backend/assets/prenda_X.jpg`

Verifica en el navegador:
- Abre http://localhost:8000/backend/assets/prenda_1.jpg
- Si no carga, revisa que el servidor esté corriendo

### El procesamiento es muy lento

- `base_steps=32` es el más rápido (menor calidad)
- Puedes reducir a `base_steps=16` para aún más velocidad (pero peor calidad)
- Aumenta a `base_steps=64` para mejor calidad (pero más lento)

### Solo algunas prendas se procesan

Revisa los logs del servidor para ver qué prendas fallaron y por qué.

## 🔮 Próximos Pasos

Este es un prototipo. Para producción considera:

1. **Usar cámara web** en lugar de archivo estático
2. **Streaming de resultados** con WebSockets para actualización en tiempo real
3. **Cache de resultados** para no reprocesar
4. **Subida de múltiples fotos** de la persona
5. **Galería dinámica** de prendas desde base de datos
6. **Guardar favoritos** del usuario

---

¡Disfruta probándote las prendas virtualmente! 👕✨
