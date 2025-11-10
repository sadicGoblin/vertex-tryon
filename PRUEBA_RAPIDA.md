# ⚡ Prueba Rápida - Procesamiento en Lote

## 🚀 Paso 1: Iniciar el Servidor

```bash
cd /Users/sadic/Desktop/rinno/vertex/backend
uvicorn main:app --reload
```

**Deberías ver:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

## 🌐 Paso 2: Abrir el Frontend

```bash
open /Users/sadic/Desktop/rinno/vertex/front/index_batch.html
```

**O manualmente:**
- Navega a `/Users/sadic/Desktop/rinno/vertex/front/`
- Abre `index_batch.html` con tu navegador

## 🎯 Paso 3: Ejecutar la Prueba

1. Verás el botón **"🎨 Ver cómo me veo con las poleras"**
2. Haz clic en el botón
3. Observa:
   - Contador regresivo de 5 segundos
   - Mensajes animados divertidos
   - 5 tarjetas mostrando las prendas originales (escala de grises)
   - Spinners de carga en cada prenda
4. Espera ~30-40 segundos
5. Las prendas irán cambiando a color conforme se completen
6. Verás el badge cambiar a "✅ ¡Listo!"
7. Haz clic en cualquier prenda para verla en grande

## 📊 Verificar en Terminal

En la terminal donde corre el servidor verás logs como:

```
============================================================
🚀 PROCESAMIENTO EN LOTE - Iniciando...
============================================================
✅ Todos los archivos encontrados
📖 Leyendo imagen de la persona: child.jpg
✅ Person image B64 length: 38200
📖 Leyendo 5 prendas...
  ✓ prenda_1.jpg: 1472045 bytes
  ✓ prenda_2.jpg: 1000631 bytes
  ✓ prenda_3.jpg: 1640613 bytes
  ✓ prenda_4.jpg: 532278 bytes
  ✓ prenda_5.jpg: 1251173 bytes
⏳ Iniciando procesamiento paralelo de 5 prendas...
   (Esto tomará aproximadamente 30-60 segundos)
🔄 Procesando prenda_1.jpg...
🔄 Procesando prenda_2.jpg...
🔄 Procesando prenda_3.jpg...
🔄 Procesando prenda_4.jpg...
🔄 Procesando prenda_5.jpg...
```

Luego verás conforme se completen:
```
✅ prenda_2.jpg completada
✅ prenda_1.jpg completada
✅ prenda_4.jpg completada
...
```

## 🔍 Verificar Archivos Estáticos

Puedes verificar que las imágenes estáticas se sirven correctamente abriendo en el navegador:

- http://localhost:8000/backend/assets/child.jpg
- http://localhost:8000/backend/assets/prenda_1.jpg
- http://localhost:8000/backend/assets/prenda_2.jpg
- etc...

## ✅ Resultado Esperado

Deberías ver:
- ✅ 5 tarjetas con las prendas procesadas
- ✅ Imágenes del niño "probándose" cada polera
- ✅ Efecto hover en las tarjetas completadas
- ✅ Modal al hacer clic mostrando imagen ampliada
- ✅ Logs en terminal confirmando éxito

## ⚠️ Si Algo Falla

### Error: "No se encuentra el archivo"
```bash
# Verifica que existan los archivos
ls -la /Users/sadic/Desktop/rinno/vertex/backend/assets/
```

### Error: "Failed to fetch"
- Verifica que el servidor esté corriendo en http://localhost:8000
- Revisa la consola del navegador (F12 o Cmd+Option+I)

### Las imágenes no se cargan
- Abre http://localhost:8000/backend/assets/prenda_1.jpg
- Si sale 404, el servidor no está sirviendo archivos estáticos

### El procesamiento está muy lento
- Normal para la primera vez (puede tardar hasta 60 segundos)
- Cada prenda toma ~30-40 segundos con base_steps=32

---

## 🎉 ¡Éxito!

Si ves las 5 prendas procesadas, **¡el sistema funciona correctamente!**

Próximos pasos:
1. Prueba con diferentes imágenes
2. Ajusta `base_steps` para velocidad vs calidad
3. Experimenta con el diseño del frontend
