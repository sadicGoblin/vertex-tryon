#!/bin/bash

# Script de inicio rápido para el servidor de Virtual Try-On

echo "🚀 Iniciando servidor de Virtual Try-On..."
echo ""

# Configurar la variable de entorno para las credenciales
export GOOGLE_APPLICATION_CREDENTIALS="$(pwd)/brand-477219-068c3a4b7064.json"

echo "✅ Variable GOOGLE_APPLICATION_CREDENTIALS configurada"
echo "📁 Ruta: $GOOGLE_APPLICATION_CREDENTIALS"
echo ""

# Verificar si el archivo de credenciales existe
if [ ! -f "$GOOGLE_APPLICATION_CREDENTIALS" ]; then
    echo "❌ Error: No se encontró el archivo de credenciales"
    echo "   Verifica que brand-477219-068c3a4b7064.json esté en la carpeta backend"
    exit 1
fi

# Verificar si las dependencias están instaladas
echo "🔍 Verificando dependencias..."
python3 -c "import fastapi, uvicorn, google.cloud.aiplatform" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Faltan dependencias. Instalando..."
    pip install -r requirements.txt
fi

echo ""
echo "✨ Iniciando servidor en http://localhost:8000"
echo "📚 Documentación API: http://localhost:8000/docs"
echo ""
echo "⚠️  Recuerda configurar ENDPOINT_ID en main.py"
echo ""
echo "Para detener el servidor, presiona Ctrl + C"
echo ""

# Iniciar el servidor
uvicorn main:app --reload --host 0.0.0.0 --port 8000
