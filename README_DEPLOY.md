# Publicar el Simulador en Render

## 1. Probar localmente

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
```

Abre http://127.0.0.1:5000

## 2. Subir a GitHub

Crea un repositorio nuevo y sube esta carpeta completa. No subas la carpeta `__pycache__`.

## 3. Crear el servicio web

En Render crea un **Web Service** y conecta el repositorio. Render puede usar el `render.yaml` incluido.

- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`

No necesitas mantener tu laptop encendida: Render ejecuta Flask en la nube.

## 4. URL

Render te asignará una dirección HTTPS similar a:
`https://simulador-cargas-electricas.onrender.com`

## Nota

La versión local usa el mismo código Flask. En producción se utiliza Gunicorn en lugar del servidor de desarrollo de Flask.
