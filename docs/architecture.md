# Arquitectura base

## Objetivo tecnico

El proyecto esta orientado a responder una sola pregunta de negocio:

`hay una persona en la sala o no`

Por eso la arquitectura inicial evita complejidad innecesaria como tracking, reconocimiento facial o entrenamiento propio.

## Flujo

1. `camera.py`
   Abre la camara y entrega frames.
2. `detector.py`
   Ejecuta YOLO y filtra solo la clase `person`.
3. `presence.py`
   Convierte detecciones puntuales en un estado estable:
   `SALA OCUPADA` o `SALA VACIA`
4. `overlay.py`
   Dibuja cajas, textos y estado actual.
5. `main.py`
   Orquesta el ciclo principal de captura, deteccion y visualizacion.

## Decisiones iniciales

- OpenCV se usa para captura y presentacion.
- YOLO preentrenado se usa para detectar personas sin entrenamiento propio.
- La deteccion no se ejecuta en todos los frames por rendimiento.
- La presencia se confirma con varios ciclos positivos.
- La ausencia se confirma despues de algunos segundos sin deteccion.

## Estructura modular

- `config.py`: lectura de `.env` y valores por defecto
- `camera.py`: wrapper de acceso a camara
- `detector.py`: integracion con YOLO
- `presence.py`: logica de presencia/ausencia
- `overlay.py`: visualizacion
- `main.py`: punto de entrada

## Evolucion sugerida

1. Medir FPS real con la camara de la sala.
2. Ajustar thresholds con pruebas reales.
3. Guardar eventos de entrada y salida.
4. Exponer resultados por API o cola de mensajes.
5. Agregar modo headless para ejecucion sin GUI.
