# 🎨 Virtual Try-On con Google Vertex AI

Aplicación web de prueba para la API de Virtual Try-On de Google Vertex AI utilizando FastAPI como backend y HTML/JavaScript vanilla como frontend.

## 📁 Estructura del Proyecto

```
vertex/
├── backend/
│   ├── main.py                           # Servidor FastAPI
│   ├── requirements.txt                   # Dependencias Python
│   └── brand-477219-068c3a4b7064.json    # Credenciales de servicio
├── front/
│   └── index.html                         # Interfaz de usuario
└── README.md                              # Este archivo
```

## 🚀 Instrucciones de Instalación y Configuración

### 1. Requisitos Previos

- Python 3.8 o superior
- Cuenta de Google Cloud con acceso a Vertex AI
- Endpoint de Virtual Try-On configurado en Vertex AI

### 2. Configuración del Backend

#### 2.1. Instalar Dependencias

Navega a la carpeta `backend` e instala las dependencias necesarias:

```bash
cd backend
pip install -r requirements.txt
```

O instala las dependencias individualmente:

```bash
pip install fastapi
pip install uvicorn[standard]
pip install python-multipart
pip install google-cloud-aiplatform
```

#### 2.2. Configurar Variables de Entorno

Establece la variable de entorno `GOOGLE_APPLICATION_CREDENTIALS` apuntando a tu archivo de credenciales de servicio:

**En macOS/Linux:**
```bash
export GOOGLE_APPLICATION_CREDENTIALS="/Users/sadic/Desktop/rinno/vertex/backend/brand-477219-068c3a4b7064.json"
```

**En Windows (CMD):**
```cmd
set GOOGLE_APPLICATION_CREDENTIALS=C:\ruta\completa\vertex\backend\brand-477219-068c3a4b7064.json
```

**En Windows (PowerShell):**
```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\ruta\completa\vertex\backend\brand-477219-068c3a4b7064.json"
```

#### 2.3. Configurar el Endpoint en main.py

Abre el archivo `backend/main.py` y actualiza las siguientes variables:

```python
PROJECT_ID = "brand-477219"  # Ya configurado
LOCATION = "us-central1"     # Cambia según tu región
ENDPOINT_ID = "TU_ENDPOINT_ID_AQUI"  # ⚠️ IMPORTANTE: Reemplaza con tu Endpoint ID
```

**¿Cómo obtener el ENDPOINT_ID?**

1. Ve a la consola de Google Cloud: https://console.cloud.google.com/
2. Navega a **Vertex AI** > **Endpoints**
3. Copia el ID del endpoint de Virtual Try-On (es un número largo)

### 3. Iniciar el Servidor Backend

Desde la carpeta `backend`, ejecuta:

```bash
uvicorn main:app --reload
```

O si estás en la raíz del proyecto:

```bash
cd backend
python main.py
```

El servidor estará disponible en: **http://localhost:8000**

Para verificar que funciona, abre en tu navegador:
- http://localhost:8000/ (debería mostrar un JSON con información del servidor)
- http://localhost:8000/docs (documentación interactiva de la API)

### 4. Abrir el Frontend

El frontend es un archivo HTML estático. Simplemente:

1. Navega a la carpeta `front`
2. Abre el archivo `index.html` directamente en tu navegador

**O desde la terminal:**

**En macOS:**
```bash
open front/index.html
```

**En Linux:**
```bash
xdg-open front/index.html
```

**En Windows:**
```cmd
start front\index.html
```

## 🎯 Uso de la Aplicación

1. **Abrir la interfaz**: Abre `front/index.html` en tu navegador
2. **Subir imagen de persona**: Haz clic en "Imagen de la Persona" y selecciona una foto
3. **Subir imagen de prenda**: Haz clic en "Imagen de la Prenda" y selecciona una foto de la ropa
4. **Seleccionar tipo de prenda**:
   - `UPPER_BODY`: Para camisetas, chaquetas, blusas
   - `LOWER_BODY`: Para pantalones, faldas, shorts
   - `FULL_BODY`: Para vestidos, mamelucos
5. **Generar**: Haz clic en el botón "✨ Generar"
6. **Ver resultado**: La imagen generada aparecerá en la página

## 🔧 Solución de Problemas

### Error: "Error de conexión"

- Verifica que el servidor FastAPI esté corriendo en http://localhost:8000
- Revisa que no haya otro servicio usando el puerto 8000

### Error: "No se recibió ninguna predicción del modelo"

- Verifica que el `ENDPOINT_ID` esté configurado correctamente
- Asegúrate de que el endpoint esté desplegado en Vertex AI
- Revisa que la región (`LOCATION`) sea correcta

### Error de autenticación

- Verifica que `GOOGLE_APPLICATION_CREDENTIALS` esté apuntando al archivo JSON correcto
- Asegúrate de que la cuenta de servicio tenga permisos para acceder a Vertex AI

### El frontend no se conecta al backend

- Abre la consola del navegador (F12) para ver errores
- Verifica que el `API_URL` en `index.html` sea `http://localhost:8000/generar-tryon`
- Revisa que CORS esté configurado correctamente en el backend

## 📚 Endpoints de la API

### GET `/`
Verifica el estado del servidor

**Respuesta:**
```json
{
  "message": "API de Virtual Try-On funcionando correctamente",
  "project_id": "brand-477219",
  "location": "us-central1",
  "endpoint_configured": true
}
```

### POST `/generar-tryon`
Genera una imagen de Virtual Try-On

**Parámetros (FormData):**
- `person_image`: Archivo de imagen (jpg, png, etc.)
- `garment_image`: Archivo de imagen (jpg, png, etc.)
- `garment_type`: String ("UPPER_BODY", "LOWER_BODY", "FULL_BODY")

**Respuesta exitosa:**
```json
{
  "success": true,
  "generated_image": "base64_encoded_image...",
  "message": "Imagen generada exitosamente"
}
```

**Respuesta de error:**
```json
{
  "success": false,
  "error": "Descripción del error",
  "message": "Error al procesar la solicitud"
}
```

## 🛠️ Desarrollo

### Detener el servidor

Presiona `Ctrl + C` en la terminal donde está corriendo uvicorn

### Logs y debugging

Los logs del servidor aparecerán en la terminal donde ejecutaste `uvicorn`

### Modificar el código

Si modificas `main.py`, el servidor se recargará automáticamente gracias al flag `--reload`

## 📝 Notas Importantes

- El archivo de credenciales `brand-477219-068c3a4b7064.json` contiene información sensible. **NO lo compartas públicamente**.
- En producción, deberías configurar CORS para permitir solo dominios específicos.
- Las imágenes se envían y reciben en formato Base64, ten en cuenta el tamaño de las imágenes.

## 🎓 Recursos Adicionales

- [Documentación de FastAPI](https://fastapi.tiangolo.com/)
- [Documentación de Vertex AI](https://cloud.google.com/vertex-ai/docs)
- [API de Virtual Try-On](https://cloud.google.com/vertex-ai/docs/generative-ai/image/virtual-try-on)

---

¡Listo para probar Virtual Try-On! 🚀
