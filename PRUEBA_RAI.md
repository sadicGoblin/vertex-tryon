# 🧪 Prueba Rápida - RAI Filter

## 🎯 Problema Detectado

La API está retornando:
```json
{"raiFilteredReason": "..."}
```

Esto significa que **el contenido está siendo bloqueado por las políticas de seguridad**.

## ⚡ Pruebas Rápidas

### 1. Prueba con BLOCK_ONLY_HIGH (Menos Restrictivo)

```
http://localhost:8000/test-single?safety=BLOCK_ONLY_HIGH
```

**Verás en terminal:**
```
⚙️  Safety Setting: BLOCK_ONLY_HIGH
🎯 Llamando a Vertex AI...
```

**Si funciona:**
```
✅ ÉXITO! Imagen generada (245678 bytes)
```

**Si falla:**
```
🚫 FILTRADO POR RAI!
   Razón: [la razón específica]
```

### 2. Prueba con BLOCK_NONE (Sin Filtrado) ⚠️

```
http://localhost:8000/test-single?safety=BLOCK_NONE
```

**⚠️ ADVERTENCIA:** Solo para pruebas de desarrollo. No usar en producción.

### 3. Comparar Diferentes Niveles

Prueba cada uno y compara:

```bash
# Más permisivo → Más restrictivo
http://localhost:8000/test-single?safety=BLOCK_NONE
http://localhost:8000/test-single?safety=BLOCK_ONLY_HIGH
http://localhost:8000/test-single?safety=BLOCK_MEDIUM_AND_ABOVE
http://localhost:8000/test-single?safety=BLOCK_LOW_AND_ABOVE
```

## 📊 Interpretar Resultados

### Caso 1: BLOCK_NONE funciona ✅
**Significa:** La imagen del niño o las prendas están activando el filtro.

**Solución:**
1. Reemplaza `child.jpg` con imagen de adulto
2. Verifica que las prendas no tengan contenido sensible
3. Para producción con menores, contacta a Google Support

### Caso 2: BLOCK_ONLY_HIGH funciona ✅
**Significa:** El nivel de seguridad por defecto era muy alto.

**Solución:**
- Ya implementado en el código
- Las llamadas ahora usan `BLOCK_ONLY_HIGH`

### Caso 3: Nada funciona ❌
**Significa:** Hay un problema con las imágenes en sí.

**Solución:**
1. Verifica que las imágenes sean válidas (JPG/PNG)
2. Verifica que no estén corruptas
3. Prueba con imágenes de stock conocidas

### Caso 4: Funciona a veces ⚠️
**Significa:** Solo algunas prendas están causando problemas.

**Solución:**
- Identifica cuál prenda falla
- Reemplázala o procésala sin esa prenda

## 🔧 Aplicar la Solución al Lote

Una vez que sepas qué nivel funciona:

1. **Edita `backend/main.py`**

Busca las líneas 164 y 278:
```python
"safetySetting": "BLOCK_ONLY_HIGH"  # Cambia aquí
```

2. **Opciones:**
```python
"safetySetting": "BLOCK_NONE"                # Más permisivo
"safetySetting": "BLOCK_ONLY_HIGH"           # Recomendado ⭐
"safetySetting": "BLOCK_MEDIUM_AND_ABOVE"    # Default
"safetySetting": "BLOCK_LOW_AND_ABOVE"       # Más restrictivo
```

3. **Reinicia el servidor**
```bash
cd backend
# Ctrl+C para detener
uvicorn main:app --reload
```

4. **Prueba el lote completo**
```bash
open front/index_batch.html
```

## 📋 Checklist

- [ ] Reiniciar servidor con nuevos cambios
- [ ] Probar `http://localhost:8000/test-single?safety=BLOCK_NONE`
- [ ] Si funciona, leer la razón de filtrado
- [ ] Decidir nivel de safety apropiado
- [ ] Actualizar código si es necesario
- [ ] Probar lote completo
- [ ] Si persiste, cambiar imágenes

## 🆘 Si Nada Funciona

1. **Cambia la imagen de la persona**
   ```bash
   # Usa una imagen de adulto en lugar de niño
   cp adult.jpg backend/assets/child.jpg
   ```

2. **Simplifica las prendas**
   - Usa prendas básicas sin personajes
   - Evita diseños con violencia o armas
   - Usa colores sólidos para prueba

3. **Revisa los logs completos**
   - Copia el `raiFilteredReason` completo
   - Búscalo en la documentación de Google
   - Contacta soporte si es necesario

---

**Siguiente paso:** Reinicia el servidor y prueba con diferentes safety settings.
