# 🔒 Corrección de Token Expuesto en Git

## ⚠️ Problema
GitHub detectó que subiste un token de Replicate en el código. Esto es un problema de seguridad.

## ✅ Solución Implementada

### 1. Variables de Entorno
- ✅ Creado archivo `.env` con el token (NO se sube a Git)
- ✅ Creado `.env.example` como plantilla
- ✅ Agregado `.env` al `.gitignore`
- ✅ Modificado `main.py` para leer desde `.env`

### 2. Instalar Nueva Dependencia

```bash
cd backend
source venv/bin/activate
pip install python-dotenv
```

### 3. Corregir el Historial de Git

Debes **reescribir el commit** que tiene el token expuesto:

#### Opción A: Modificar el último commit (Recomendado)

```bash
cd /Users/sadic/Desktop/rinno/vertex

# 1. Agregar los cambios de seguridad
git add .gitignore backend/.env.example backend/main.py backend/requirements.txt

# 2. Modificar el último commit (reemplaza el que tiene el token)
git commit --amend -m "Implementar superhéroes con Replicate API (usando variables de entorno)"

# 3. Forzar el push (CUIDADO: solo si no han hecho pull otros)
git push --force origin main
```

#### Opción B: Crear un nuevo commit de corrección

```bash
cd /Users/sadic/Desktop/rinno/vertex

# 1. Agregar todos los cambios
git add .

# 2. Crear commit de corrección
git commit -m "Mover token de Replicate a variables de entorno"

# 3. Push normal
git push origin main
```

### 4. Regenerar el Token de Replicate (IMPORTANTE)

⚠️ **El token ya está expuesto en el historial de Git**, debes:

1. Ir a https://replicate.com/account/api-tokens
2. **Revocar** el token actual que estaba en el código
3. **Generar** un nuevo token
4. **Actualizar** el archivo `.env` con el nuevo token:

```bash
# En backend/.env
REPLICATE_API_TOKEN=tu_nuevo_token_aqui
```

### 5. Verificar que Funciona

```bash
cd backend
source venv/bin/activate
python main.py
```

Deberías ver:
```
✅ REPLICATE_API_TOKEN cargado exitosamente
```

## 📝 Estructura Final

```
vertex/
├── .gitignore              # Incluye .env
├── backend/
│   ├── .env               # Token real (NO en Git) ❌
│   ├── .env.example       # Plantilla (SÍ en Git) ✅
│   ├── main.py            # Lee desde .env ✅
│   └── requirements.txt   # Incluye python-dotenv ✅
```

## ✅ Checklist

- [ ] Instalar `python-dotenv`
- [ ] Crear archivo `.env` con el token
- [ ] Verificar que `.env` está en `.gitignore`
- [ ] Modificar/corregir el commit con `--amend` o nuevo commit
- [ ] **Regenerar token en Replicate** (MUY IMPORTANTE)
- [ ] Actualizar `.env` con el nuevo token
- [ ] Push exitoso a GitHub
- [ ] Verificar que la app funciona

## 🚀 Después de Corregir

```bash
# Verificar que .env no está en Git
git status

# .env NO debe aparecer en la lista
# Si aparece, agregalo a .gitignore

# Push
git push origin main
```

## 🔐 Buenas Prácticas

✅ **Hacer:**
- Usar variables de entorno para secrets
- Incluir `.env` en `.gitignore`
- Crear `.env.example` para documentar
- Regenerar tokens si se exponen

❌ **NO Hacer:**
- Hardcodear tokens/passwords en código
- Subir archivos `.env` a Git
- Compartir tokens en público
- Ignorar advertencias de GitHub
