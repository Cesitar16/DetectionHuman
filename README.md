# DetectionHuman

Proyecto base para detectar si hay o no una persona dentro de una sala usando una camara normal, OpenCV y un modelo YOLO preentrenado.

La version funcional del v1 esta orientada a **Windows nativo**. Docker se mantiene en el repositorio como apoyo secundario, no como runtime validado para webcam local en Windows.

## Objetivo

El sistema busca responder una sola pregunta:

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
- PowerShell para flujo operativo en Windows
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
|   |-- prepare_model.ps1
|   |-- run_local.ps1
|   `-- validate_camera.ps1
|-- src/
|   `-- human_detection/
|       |-- __init__.py
|       |-- __main__.py
|       |-- camera.py
|       |-- cli.py
|       |-- config.py
|       |-- detector.py
|       |-- main.py
|       |-- model_manager.py
|       |-- overlay.py
|       `-- presence.py
`-- tests/
    |-- test_config.py
    |-- test_model_manager.py
    `-- test_presence.py
```

## Flujo funcional

1. OpenCV abre la camara y lee frames.
2. Ultralytics prepara el modelo YOLO y lo deja persistido en `.\models`.
3. Cada cierto numero de frames se ejecuta YOLO.
4. Se filtra solo la clase `person`.
5. Si hay al menos una deteccion valida:
   `estado = SALA OCUPADA`
6. Si deja de detectar durante un tiempo configurable:
   `estado = SALA VACIA`

## Preparacion local en Windows

### 1. Instalar dependencias

```powershell
.\scripts\bootstrap.ps1 -Dev
```

### 2. Descargar y dejar listo el modelo YOLO

```powershell
.\scripts\prepare_model.ps1
```

Esto descarga el modelo indicado en `YOLO_MODEL` y lo deja persistido en `.\models`.

### 3. Validar la camara

```powershell
.\scripts\validate_camera.ps1
```

### 4. Ejecutar localmente

```powershell
.\scripts\run_local.ps1
```

Si quieres omitir la preparacion del modelo porque ya existe localmente:

```powershell
.\scripts\run_local.ps1 -SkipModelPreparation
```

Tambien puedes ejecutar a mano desde `.venv`:

```powershell
$env:PYTHONPATH = ".\src"
.\.venv\Scripts\python.exe -m human_detection prepare-model
.\.venv\Scripts\python.exe -m human_detection validate-camera
.\.venv\Scripts\python.exe -m human_detection run
```

## Variables de entorno principales

- `CAMERA_INDEX`: indice de camara de OpenCV
- `FRAME_WIDTH` y `FRAME_HEIGHT`: resolucion solicitada
- `DETECTION_EVERY_N_FRAMES`: cada cuantos frames correr YOLO
- `PERSON_CONFIDENCE`: confianza minima para aceptar `person`
- `PRESENCE_CONFIRM_FRAMES`: ciclos positivos necesarios para confirmar presencia
- `ABSENCE_CONFIRM_SECONDS`: segundos sin persona para confirmar ausencia
- `YOLO_MODEL`: modelo YOLO a usar, por ejemplo `yolov8n.pt`
- `MODEL_DIR`: carpeta donde se guarda el modelo descargado por Ultralytics
- `SHOW_WINDOW`: mostrar ventana en vivo
- `SAVE_SNAPSHOTS`: guardar imagen cuando se confirma ocupacion
- `SNAPSHOT_DIR`: carpeta para capturas
- `LOG_DIR`: carpeta para logs de ejecucion

## Descarga del modelo

La descarga del modelo la hace **Ultralytics**, no OpenCV.

- Si `YOLO_MODEL` es un nombre simple como `yolov8n.pt`, el proyecto lo descarga automaticamente a `MODEL_DIR`.
- Si `YOLO_MODEL` es una ruta explicita como `models\custom.pt`, el archivo debe existir y no se descarga.
- Una vez descargado, el proyecto reutiliza el mismo archivo local sin depender de una cache global oculta.

## Runtime operativo

El flujo recomendado para validar todo en Windows es:

1. `.\scripts\bootstrap.ps1 -Dev`
2. `.\scripts\prepare_model.ps1`
3. `.\scripts\validate_camera.ps1`
4. `.\scripts\run_local.ps1`

Durante la ejecucion:

- `q` o `Esc` cierran la ventana
- el estado cambia entre `SALA OCUPADA` y `SALA VACIA`
- los logs se escriben en `data\logs\human_detection.log`
- si `SAVE_SNAPSHOTS=true`, se guardan capturas en `data\snapshots`

## Troubleshooting Windows

### La camara no abre

- cierra Teams, Zoom, navegador u otra app que pueda estar usando la webcam
- prueba cambiar `CAMERA_INDEX` en `.env` a `1` o `2`
- ejecuta `.\scripts\validate_camera.ps1` para confirmar el acceso antes de correr el detector

### El modelo no descarga

- verifica conexion a internet en la primera ejecucion
- vuelve a correr `.\scripts\prepare_model.ps1`
- si defines una ruta explicita en `YOLO_MODEL`, asegurate de que el archivo exista

### La deteccion va lenta

- usa `yolov8n.pt`
- baja `FRAME_WIDTH` y `FRAME_HEIGHT`
- aumenta `DETECTION_EVERY_N_FRAMES`

### La deteccion parpadea

- sube `PRESENCE_CONFIRM_FRAMES`
- aumenta `ABSENCE_CONFIRM_SECONDS`
- ajusta `PERSON_CONFIDENCE`

## Docker

`Dockerfile` y `docker-compose.yml` se conservan en el repo, pero **no forman parte del runtime validado del v1 para webcam local en Windows**.

## Siguientes pasos recomendados

1. Validar la camara y el angulo real de la sala.
2. Ajustar umbral de confianza y frecuencia de deteccion.
3. Probar estabilidad de `ocupada/vacia` con escenas reales.
4. Agregar logs de eventos o integracion con backend.
5. Evaluar si conviene un modelo mas liviano o mas preciso.

## Documentacion

- Arquitectura: `docs/architecture.md`
- Roadmap por etapas: `docs/development-roadmap.md`
