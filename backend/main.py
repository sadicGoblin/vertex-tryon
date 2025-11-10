from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from google.cloud import aiplatform
from google.cloud.aiplatform.gapic.schema import predict
from google.cloud.aiplatform_v1.types import PredictRequest
from google.cloud.aiplatform_v1.services.prediction_service import PredictionServiceClient
import base64
import json
import logging
import asyncio
from pathlib import Path
from typing import Dict, Any

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================
# CONFIGURACIÓN - REEMPLAZA ESTOS VALORES
# ============================================
PROJECT_ID = "brand-477219"  # Tu Project ID de Google Cloud
LOCATION = "us-central1"  # Región del endpoint (ej: us-central1)

# ¡YA NO NECESITAS ESTA LÍNEA!
# ENDPOINT_ID = "TU_ENDPOINT_ID_AQUI"

# Este es el nombre del modelo pre-alojado por Google
MODEL_NAME = "virtual-try-on-preview-08-04"
# ============================================

app = FastAPI(title="Virtual Try-On API")

# Montar directorio de assets como archivos estáticos
assets_path = Path(__file__).parent / "assets"
if assets_path.exists():
    app.mount("/backend/assets", StaticFiles(directory=str(assets_path)), name="assets")

# Configurar CORS para permitir peticiones desde el frontend local
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "file://",
        "*"  # En producción, especifica los orígenes exactos
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar el cliente de Vertex AI
prediction_service_client = PredictionServiceClient(
    client_options={"api_endpoint": f"{LOCATION}-aiplatform.googleapis.com"}
)


@app.get("/")
async def root():
    """Endpoint de prueba para verificar que el servidor está funcionando"""
    return {
        "message": "API de Virtual Try-On funcionando correctamente",
        "project_id": PROJECT_ID,
        "location": LOCATION,
        "model_name": MODEL_NAME,
        "status": "ready"
    }


@app.post("/generar-tryon")
async def generar_tryon(
    person_image: UploadFile = File(..., description="Imagen de la persona"),
    garment_image: UploadFile = File(..., description="Imagen de la prenda"),
    base_steps: int = Form(32, description="Número de pasos de sampling (1-150)"),
    sample_count: int = Form(1, description="Número de imágenes a generar (1-4)")
):
    """
    Endpoint para generar una imagen de Virtual Try-On usando Vertex AI
    
    Args:
        person_image: Archivo de imagen de la persona
        garment_image: Archivo de imagen de la prenda (producto)
        base_steps: Número de pasos de sampling (mayor = mejor calidad, menor = mejor latencia)
        sample_count: Número de imágenes a generar
    
    Returns:
        JSON con la(s) imagen(es) generada(s) en Base64
    """
    logger.info("="*60)
    logger.info("🚀 Nueva solicitud de Virtual Try-On")
    logger.info(f"📁 Person image: {person_image.filename} ({person_image.content_type})")
    logger.info(f"👕 Garment image: {garment_image.filename} ({garment_image.content_type})")
    logger.info(f"⚙️  Parameters: base_steps={base_steps}, sample_count={sample_count}")
    try:
        # Validar parámetros
        if not (1 <= base_steps <= 150):
            logger.error(f"❌ base_steps fuera de rango: {base_steps}")
            return {
                "success": False,
                "error": "base_steps debe estar entre 1 y 150"
            }
        
        if not (1 <= sample_count <= 4):
            logger.error(f"❌ sample_count fuera de rango: {sample_count}")
            return {
                "success": False,
                "error": "sample_count debe estar entre 1 y 4"
            }
        
        # Leer el contenido de las imágenes
        logger.info("📖 Leyendo imágenes...")
        person_image_bytes = await person_image.read()
        garment_image_bytes = await garment_image.read()
        
        logger.info(f"✅ Person image size: {len(person_image_bytes)} bytes")
        logger.info(f"✅ Garment image size: {len(garment_image_bytes)} bytes")
        
        # Validar tamaño (10 MB límite)
        max_size = 10 * 1024 * 1024  # 10 MB
        if len(person_image_bytes) > max_size:
            logger.error(f"❌ Person image demasiado grande: {len(person_image_bytes)} bytes")
            return {
                "success": False,
                "error": "La imagen de la persona excede el límite de 10 MB"
            }
        
        if len(garment_image_bytes) > max_size:
            logger.error(f"❌ Garment image demasiado grande: {len(garment_image_bytes)} bytes")
            return {
                "success": False,
                "error": "La imagen de la prenda excede el límite de 10 MB"
            }
        
        # Codificar las imágenes a Base64
        logger.info("🔄 Codificando imágenes a Base64...")
        person_image_b64 = base64.b64encode(person_image_bytes).decode('utf-8')
        garment_image_b64 = base64.b64encode(garment_image_bytes).decode('utf-8')
        logger.info(f"✅ Person image B64 length: {len(person_image_b64)}")
        logger.info(f"✅ Garment image B64 length: {len(garment_image_b64)}")
        
        # Construir el cuerpo de la solicitud según la documentación de Google
        # Estructura correcta: personImage + productImages (array)
        instances = [{
            "personImage": {
                "image": {
                    "bytesBase64Encoded": person_image_b64
                }
            },
            "productImages": [
                {
                    "image": {
                        "bytesBase64Encoded": garment_image_b64
                    }
                }
            ]
        }]
        
        # Parámetros opcionales
        parameters = {
            "baseSteps": base_steps,
            "sampleCount": sample_count,
            "safetySetting": "BLOCK_ONLY_HIGH",  # Reducir filtrado
            "personGeneration": "ALLOW_ALL"  # Permitir todas las edades (ALLOW_ADULT, ALLOW_ALL)
        }
        
        logger.info("📦 Request structure:")
        logger.info(f"   - instances[0].personImage: ✓")
        logger.info(f"   - instances[0].productImages: ✓ (1 item)")
        logger.info(f"   - parameters.baseSteps: {base_steps}")
        logger.info(f"   - parameters.sampleCount: {sample_count}")
        logger.info(f"   - parameters.safetySetting: BLOCK_ONLY_HIGH")
        logger.info(f"   - parameters.personGeneration: ALLOW_ALL")
        
        # Construir el endpoint completo
        endpoint = f"projects/{PROJECT_ID}/locations/{LOCATION}/publishers/google/models/{MODEL_NAME}"
        logger.info(f"🎯 Endpoint: {endpoint}")
        
        # Realizar la predicción
        logger.info("⏳ Enviando request a Vertex AI...")
        response = prediction_service_client.predict(
            endpoint=endpoint,
            instances=instances,
            parameters=parameters
        )
        logger.info("✅ Respuesta recibida de Vertex AI")
        
        # Extraer las imágenes generadas de la respuesta
        if response.predictions:
            logger.info(f"📊 Número de predicciones: {len(response.predictions)}")
            
            results = []
            for idx, prediction in enumerate(response.predictions):
                pred_dict = dict(prediction)
                logger.info(f"   Predicción {idx+1}:")
                logger.info(f"     - mimeType: {pred_dict.get('mimeType', 'N/A')}")
                logger.info(f"     - bytesBase64Encoded: {'✓' if 'bytesBase64Encoded' in pred_dict else '✗'}")
                
                generated_image_b64 = pred_dict.get('bytesBase64Encoded', '')
                mime_type = pred_dict.get('mimeType', 'image/png')
                
                results.append({
                    "image": generated_image_b64,
                    "mimeType": mime_type
                })
            
            logger.info("🎉 Imágenes generadas exitosamente")
            logger.info("="*60)
            
            return {
                "success": True,
                "generated_image": results[0]["image"],  # Primera imagen para compatibilidad
                "images": results,  # Todas las imágenes
                "count": len(results),
                "message": f"{'Imagen' if len(results) == 1 else str(len(results)) + ' imágenes'} generada(s) exitosamente"
            }
        else:
            logger.error("❌ No se recibió ninguna predicción del modelo")
            logger.info("="*60)
            return {
                "success": False,
                "error": "No se recibió ninguna predicción del modelo"
            }
            
    except Exception as e:
        logger.error(f"💥 ERROR: {type(e).__name__}")
        logger.error(f"   Mensaje: {str(e)}")
        logger.error("="*60)
        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__,
            "message": "Error al procesar la solicitud"
        }


# ============================================
# ENDPOINT DE PROCESAMIENTO EN LOTE
# ============================================

def call_vto_individual(
    person_image_b64: str,
    garment_image_b64: str,
    garment_name: str,
    base_steps: int = 32
) -> Dict[str, Any]:
    """
    Función helper para llamar a la API de Virtual Try-On de forma síncrona.
    Se ejecutará en un thread separado para permitir paralelismo.
    
    Args:
        person_image_b64: Imagen de la persona en Base64
        garment_image_b64: Imagen de la prenda en Base64
        garment_name: Nombre de la prenda (para identificación)
        base_steps: Número de pasos de sampling
    
    Returns:
        Diccionario con el resultado de la generación
    """
    try:
        logger.info(f"🔄 Procesando {garment_name}...")
        
        # Construir el request según la documentación de Google
        instances = [{
            "personImage": {
                "image": {
                    "bytesBase64Encoded": person_image_b64
                }
            },
            "productImages": [{
                "image": {
                    "bytesBase64Encoded": garment_image_b64
                }
            }]
        }]
        
        parameters = {
            "baseSteps": base_steps,
            "sampleCount": 1,
            "safetySetting": "BLOCK_ONLY_HIGH",  # Reducir filtrado
            "personGeneration": "ALLOW_ALL"  # Permitir todas las edades
        }
        
        # Endpoint de Vertex AI
        endpoint = f"projects/{PROJECT_ID}/locations/{LOCATION}/publishers/google/models/{MODEL_NAME}"
        
        # Llamar a la API (síncrona/bloqueante)
        response = prediction_service_client.predict(
            endpoint=endpoint,
            instances=instances,
            parameters=parameters
        )
        
        # Extraer la imagen generada
        if response.predictions:
            pred_dict = dict(response.predictions[0])
            logger.info(f"📦 {garment_name} - Contenido de predicción: {list(pred_dict.keys())}")
            
            # Verificar si fue filtrado por RAI
            if 'raiFilteredReason' in pred_dict:
                rai_reason = pred_dict.get('raiFilteredReason', 'Sin razón especificada')
                logger.error(f"🚫 {garment_name} - FILTRADO POR RAI!")
                logger.error(f"   Razón: {rai_reason}")
                return {
                    "prenda": garment_name,
                    "error": f"Contenido filtrado por políticas de seguridad: {rai_reason}",
                    "success": False,
                    "raiFilteredReason": rai_reason
                }
            
            generated_image_b64 = pred_dict.get('bytesBase64Encoded', '')
            mime_type = pred_dict.get('mimeType', 'image/png')
            
            logger.info(f"   - bytesBase64Encoded presente: {'✓' if 'bytesBase64Encoded' in pred_dict else '✗'}")
            logger.info(f"   - Longitud B64: {len(generated_image_b64) if generated_image_b64 else 0}")
            logger.info(f"   - mimeType: {mime_type}")
            
            if not generated_image_b64:
                logger.error(f"❌ {garment_name} - Imagen vacía en la respuesta!")
                logger.error(f"   Predicción completa: {pred_dict}")
                return {
                    "prenda": garment_name,
                    "error": "La API retornó una imagen vacía",
                    "success": False,
                    "pred_keys": list(pred_dict.keys()),
                    "pred_dict": str(pred_dict)
                }
            
            logger.info(f"✅ {garment_name} completada exitosamente")
            
            return {
                "prenda": garment_name,
                "imagen_generada": generated_image_b64,
                "mimeType": mime_type,
                "success": True
            }
        else:
            logger.error(f"❌ {garment_name} - No se recibió predicción")
            return {
                "prenda": garment_name,
                "error": "No se recibió predicción del modelo",
                "success": False
            }
            
    except Exception as e:
        logger.error(f"💥 Error en {garment_name}: {str(e)}")
        return {
            "prenda": garment_name,
            "error": str(e),
            "success": False
        }


@app.get("/test-single")
async def test_single(safety: str = "BLOCK_ONLY_HIGH"):
    """
    Endpoint de prueba para verificar que la API funciona con UNA sola prenda
    
    Args:
        safety: Nivel de seguridad (BLOCK_NONE, BLOCK_ONLY_HIGH, BLOCK_MEDIUM_AND_ABOVE, BLOCK_LOW_AND_ABOVE)
    
    Ejemplos:
        http://localhost:8000/test-single
        http://localhost:8000/test-single?safety=BLOCK_NONE
        http://localhost:8000/test-single?safety=BLOCK_ONLY_HIGH
    """
    logger.info("="*60)
    logger.info(f"🧪 TEST - Procesando una sola prenda (safety={safety})")
    logger.info("="*60)
    
    try:
        assets_dir = Path(__file__).parent / "assets"
        person_path = assets_dir / "child.jpg"
        garment_path = assets_dir / "prenda_1.jpg"
        
        # Leer imágenes
        with open(person_path, 'rb') as f:
            person_bytes = f.read()
        with open(garment_path, 'rb') as f:
            garment_bytes = f.read()
        
        person_b64 = base64.b64encode(person_bytes).decode('utf-8')
        garment_b64 = base64.b64encode(garment_bytes).decode('utf-8')
        
        logger.info(f"📖 Person B64 length: {len(person_b64)}")
        logger.info(f"📖 Garment B64 length: {len(garment_b64)}")
        
        # Construir request manualmente con safety setting personalizado
        instances = [{
            "personImage": {
                "image": {
                    "bytesBase64Encoded": person_b64
                }
            },
            "productImages": [{
                "image": {
                    "bytesBase64Encoded": garment_b64
                }
            }]
        }]
        
        parameters = {
            "baseSteps": 32,
            "sampleCount": 1,
            "safetySetting": safety,
            "personGeneration": "ALLOW_ALL"  # Permitir todas las edades
        }
        
        endpoint = f"projects/{PROJECT_ID}/locations/{LOCATION}/publishers/google/models/{MODEL_NAME}"
        
        logger.info(f"⚙️  Safety Setting: {safety}")
        logger.info(f"⚙️  Person Generation: ALLOW_ALL")
        logger.info(f"🎯 Llamando a Vertex AI...")
        
        # Llamar a la API
        response = prediction_service_client.predict(
            endpoint=endpoint,
            instances=instances,
            parameters=parameters
        )
        
        # Procesar respuesta
        if response.predictions:
            pred_dict = dict(response.predictions[0])
            logger.info(f"📦 Contenido de predicción: {list(pred_dict.keys())}")
            
            # Verificar si fue filtrado
            if 'raiFilteredReason' in pred_dict:
                rai_reason = pred_dict.get('raiFilteredReason', 'Sin razón')
                logger.error(f"🚫 FILTRADO POR RAI!")
                logger.error(f"   Razón: {rai_reason}")
                return {
                    "success": False,
                    "error": f"Contenido filtrado: {rai_reason}",
                    "raiFilteredReason": rai_reason,
                    "safetySetting_used": safety,
                    "suggestion": "Prueba con safety=BLOCK_NONE o cambia las imágenes"
                }
            
            generated_image_b64 = pred_dict.get('bytesBase64Encoded', '')
            if generated_image_b64:
                logger.info(f"✅ ÉXITO! Imagen generada ({len(generated_image_b64)} bytes)")
                return {
                    "success": True,
                    "imagen_generada": generated_image_b64,
                    "mimeType": pred_dict.get('mimeType', 'image/png'),
                    "safetySetting_used": safety
                }
            else:
                logger.error(f"❌ Imagen vacía")
                return {
                    "success": False,
                    "error": "Imagen vacía en respuesta",
                    "pred_dict": str(pred_dict)
                }
        
        logger.info("="*60)
        return {"success": False, "error": "No predictions"}
        
    except Exception as e:
        logger.error(f"💥 ERROR: {str(e)}")
        logger.info("="*60)
        return {"success": False, "error": str(e)}


@app.get("/generar-lote-estatico")
async def generar_lote_estatico():
    """
    Endpoint para procesar 5 prendas en paralelo contra una imagen de un niño.
    Usa archivos locales del servidor en la carpeta ./assets/
    
    Returns:
        JSON con lista de resultados de las 5 prendas procesadas
    """
    logger.info("="*60)
    logger.info("🚀 PROCESAMIENTO EN LOTE - Iniciando...")
    logger.info("="*60)
    
    try:
        # Definir rutas de archivos
        assets_dir = Path(__file__).parent / "assets"
        person_path = assets_dir / "child.jpg"
        garment_names = ["prenda_1.jpg", "prenda_2.jpg", "prenda_3.jpg", "prenda_4.jpg", "prenda_5.jpg"]
        
        # Validar que existan los archivos
        if not person_path.exists():
            logger.error(f"❌ No se encuentra: {person_path}")
            return {
                "success": False,
                "error": f"No se encuentra el archivo de la persona: {person_path}"
            }
        
        # Verificar prendas
        for garment_name in garment_names:
            garment_path = assets_dir / garment_name
            if not garment_path.exists():
                logger.error(f"❌ No se encuentra: {garment_path}")
                return {
                    "success": False,
                    "error": f"No se encuentra el archivo: {garment_name}"
                }
        
        logger.info(f"✅ Todos los archivos encontrados")
        
        # Leer y codificar la imagen de la persona (una sola vez)
        logger.info(f"📖 Leyendo imagen de la persona: {person_path.name}")
        with open(person_path, 'rb') as f:
            person_image_bytes = f.read()
        person_image_b64 = base64.b64encode(person_image_bytes).decode('utf-8')
        logger.info(f"✅ Person image B64 length: {len(person_image_b64)}")
        
        # Leer y codificar las 5 prendas
        logger.info(f"📖 Leyendo 5 prendas...")
        garments_b64 = []
        for garment_name in garment_names:
            garment_path = assets_dir / garment_name
            with open(garment_path, 'rb') as f:
                garment_bytes = f.read()
            garment_b64 = base64.b64encode(garment_bytes).decode('utf-8')
            garments_b64.append((garment_name, garment_b64))
            logger.info(f"  ✓ {garment_name}: {len(garment_bytes)} bytes")
        
        # Procesar las 5 prendas EN PARALELO usando asyncio.gather + asyncio.to_thread
        logger.info("⏳ Iniciando procesamiento paralelo de 5 prendas...")
        logger.info("   (Esto tomará aproximadamente 30-60 segundos)")
        
        # Crear tareas para ejecutar en paralelo
        tasks = [
            asyncio.to_thread(
                call_vto_individual,
                person_image_b64,
                garment_b64,
                garment_name,
                32  # base_steps = 32 para mayor velocidad
            )
            for garment_name, garment_b64 in garments_b64
        ]
        
        # Ejecutar todas las llamadas en paralelo
        resultados = await asyncio.gather(*tasks)
        
        # Contar éxitos
        exitosos = sum(1 for r in resultados if r.get("success", False))
        fallidos = len(resultados) - exitosos
        
        logger.info("="*60)
        logger.info(f"🎉 PROCESAMIENTO COMPLETO")
        logger.info(f"   ✅ Exitosos: {exitosos}")
        logger.info(f"   ❌ Fallidos: {fallidos}")
        logger.info("="*60)
        
        return {
            "success": True,
            "resultados": resultados,
            "total": len(resultados),
            "exitosos": exitosos,
            "fallidos": fallidos,
            "message": f"Procesadas {exitosos} de {len(resultados)} prendas exitosamente"
        }
        
    except Exception as e:
        logger.error(f"💥 ERROR GENERAL: {str(e)}")
        logger.error("="*60)
        return {
            "success": False,
            "error": str(e),
            "message": "Error al procesar el lote"
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
