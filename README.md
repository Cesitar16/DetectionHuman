# DetectionHuman

Proyecto base para detectar si hay o no una persona dentro de una sala usando una camara normal, OpenCV y un modelo YOLO preentrenado.

## Objetivo

El sistema busca resolver una pregunta simple:

> `hay persona` o `no hay persona`

La idea es mantener el alcance controlado:

- capturar video desde una camara normal
- ejecutar deteccion de personas con YOLO cada cierto numero de frames
- estabilizar el estado para evitar parpadeos
- exponer un punto de partida limpio para seguir desarrollando

## Stack inicial

- Python 3.11
- OpenCV para captura y visualizacion
- YOLO via `ultralytics` para detectar la clase `person`
- Docker para entorno reproducible
- `pytest` y `ruff` para pruebas y calidad

## Estructura del proyecto

```text
DetectionHuman/
|-- .env.example
|-- .gitignore
|-- Dockerfile
|-- README.md
|-- docker-compose.yml
|-- pyproject.toml
|-- requirements.txt
|-- requirements-dev.txt
|-- data/
|   |-- logs/
|   `-- snapshots/
|-- docs/
|   |-- architecture.md
|   `-- development-roadmap.md
|-- models/
|-- scripts/
|   |-- bootstrap.ps1
|   `-- run_local.ps1
|-- src/
|   `-- human_detection/
|       |-- __init__.py
|       |-- __main__.py
|       |-- camera.py
|       |-- config.py
|       |-- detector.py
|       |-- main.py
|       |-- overlay.py
|       `-- presence.py
`-- tests/
    `-- test_presence.py
```

## Flujo funcional pensado

1. OpenCV abre la camara y lee frames.
2. Cada cierto numero de frames se ejecuta YOLO.
3. Se filtra solo la clase `person`.
4. Si hay al menos una deteccion con confianza suficiente:
   `estado = SALA OCUPADA`
5. Si deja de detectar durante un tiempo configurable:
   `estado = SALA VACIA`

## Preparacion local

El repositorio queda preparado para trabajar con `.venv`.

### 1. Instalar dependencias

```powershell
.\scripts\bootstrap.ps1 -Dev
```

### 2. Crear configuracion local

Si no existe `.env`, puedes copiar el ejemplo:

```powershell
Copy-Item .env.example .env
```

### 3. Ejecutar localmente

```powershell
.\scripts\run_local.ps1
```

Tambien puedes ejecutar a mano:

```powershell
$env:PYTHONPATH = ".\src"
.\.venv\Scripts\python.exe -m human_detection
```

## Variables de entorno principales

- `CAMERA_INDEX`: indice de camara de OpenCV
- `FRAME_WIDTH` y `FRAME_HEIGHT`: resolucion solicitada
- `DETECTION_EVERY_N_FRAMES`: cada cuantos frames correr YOLO
- `PERSON_CONFIDENCE`: confianza minima para aceptar `person`
- `PRESENCE_CONFIRM_FRAMES`: ciclos positivos necesarios para confirmar presencia
- `ABSENCE_CONFIRM_SECONDS`: segundos sin persona para confirmar ausencia
- `YOLO_MODEL`: modelo YOLO a usar, por ejemplo `yolov8n.pt`
- `SHOW_WINDOW`: mostrar ventana en vivo
- `SAVE_SNAPSHOTS`: guardar imagen cuando se confirma ocupacion

## Docker

Hay soporte base con `Dockerfile` y `docker-compose.yml`.

```powershell
docker compose up --build
```

Importante:

- El acceso a webcam desde Docker suele ser directo en Linux.
- En Windows, lo mas practico para una camara local suele ser correr la app en el host y usar Docker como entorno de apoyo.
- El compose incluye un perfil `linux-camera` para mapear `/dev/video0` cuando corresponda.

## Siguientes pasos recomendados

1. Validar la camara y el angulo real de la sala.
2. Ajustar umbral de confianza y frecuencia de deteccion.
3. Probar estabilidad de `ocupada/vacia` con escenas reales.
4. Agregar logs de eventos o integracion con backend.
5. Evaluar si conviene un modelo mas liviano o mas preciso.

## Documentacion

- Arquitectura: `docs/architecture.md`
- Roadmap por etapas: `docs/development-roadmap.md`
