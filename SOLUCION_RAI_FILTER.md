# 🚫 Solución al Problema de RAI Filter

## ❌ El Problema

La API de Vertex AI está retornando:
```
'raiFilteredReason'
```

En lugar de:
```
'bytesBase64Encoded'
```

Esto significa que **el contenido está siendo bloqueado por las políticas de seguridad de Google (Responsible AI)**.

## 🔍 ¿Por Qué Pasa Esto?

Google tiene filtros de contenido que pueden bloquear imágenes si:
1. La imagen de la persona es de un menor de edad
2. La combinación persona + prenda genera algo inapropiado
3. Las imágenes tienen contenido sensible o violento
4. Problemas de privacidad o seguridad

En tu caso, estás usando una imagen de un **niño** (`child.jpg`), lo cual puede activar filtros de protección infantil.

## ✅ Soluciones Implementadas

### 1. Parámetro `safetySetting`

He agregado el parámetro `safetySetting: "BLOCK_ONLY_HIGH"` a todas las llamadas.

**Opciones disponibles:**
- `BLOCK_NONE` - Sin filtrado (más permisivo, pero puede violar políticas)
- `BLOCK_ONLY_HIGH` - Solo bloquea contenido de alta severidad ⭐ **RECOMENDADO**
- `BLOCK_MEDIUM_AND_ABOVE` - Bloquea medio y alto (default)
- `BLOCK_LOW_AND_ABOVE` - Más restrictivo

### 2. Logging Detallado

Ahora verás exactamente **por qué** fue filtrado:
```
🚫 prenda_1.jpg - FILTRADO POR RAI!
   Razón: [razón específica de Google]
```

### 3. Endpoint de Prueba con Diferentes Niveles

He creado un endpoint para probar con diferentes configuraciones de seguridad.

## 🧪 Cómo Probar Ahora

### Paso 1: Prueba Simple
```bash
# Abre en tu navegador:
http://localhost:8000/test-single
```

Verás en la terminal:
```
🚫 prenda_1.jpg - FILTRADO POR RAI!
   Razón: [la razón exacta]
```

O si funciona:
```
✅ prenda_1.jpg completada exitosamente
```

### Paso 2: Verificar la Razón

Copia el valor de `raiFilteredReason` que aparece en el JSON y búscalo en la documentación de Google.

## 🛠️ Soluciones Alternativas

### Opción 1: Cambiar la Imagen de la Persona

Si el problema es la imagen del niño, prueba con:
- Una imagen de un adulto
- Una imagen más formal/menos personal
- Una foto de stock que ya haya sido validada

### Opción 2: Usar BLOCK_NONE (⚠️ Riesgoso)

**Solo para desarrollo/pruebas:**

Edita `backend/main.py` líneas 164 y 278:
```python
"safetySetting": "BLOCK_NONE"  # ⚠️ Solo para pruebas
```

**IMPORTANTE:** Esto puede violar los términos de servicio de Google si generas contenido inapropiado.

### Opción 3: Cambiar las Prendas

Si alguna prenda tiene contenido sensible (personajes con violencia, etc.), reemplázala.

### Opción 4: Solicitar Excepción a Google

Para producción con menores, necesitas:
1. Contactar a Google Cloud Support
2. Explicar tu caso de uso
3. Solicitar una excepción para contenido de menores
4. Implementar salvaguardas adicionales

## 📋 Checklist de Diagnóstico

- [ ] Revisar qué dice `raiFilteredReason` en los logs
- [ ] Probar con `safetySetting: "BLOCK_ONLY_HIGH"`
- [ ] Probar con una imagen de adulto en lugar del niño
- [ ] Verificar que las prendas no tengan contenido sensible
- [ ] Si nada funciona, usar `BLOCK_NONE` solo para pruebas
- [ ] Contactar soporte de Google para producción

## 🎯 Próximos Pasos

1. **Reinicia el servidor:**
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

2. **Prueba el endpoint:**
   ```
   http://localhost:8000/test-single
   ```

3. **Lee la razón específica** en los logs

4. **Ajusta según sea necesario:**
   - Cambiar imagen de persona
   - Cambiar imágenes de prendas
   - Ajustar `safetySetting`

## 📞 Soporte Adicional

Si el problema persiste:
1. Copia el contenido completo de `raiFilteredReason`
2. Revisa la documentación: https://cloud.google.com/vertex-ai/docs/generative-ai/image/responsible-ai
3. Contacta a Google Cloud Support

---

**Nota:** El filtrado de contenido es una medida de seguridad importante. Si estás construyendo una aplicación para menores, asegúrate de cumplir con todas las regulaciones y mejores prácticas de protección infantil.
