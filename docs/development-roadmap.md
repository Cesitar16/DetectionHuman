# Roadmap de desarrollo

## Etapa 1: prueba de camara

Objetivo:

- abrir la camara
- mostrar imagen
- cerrar correctamente

Si esta etapa falla, no conviene avanzar todavia con deteccion.

## Etapa 2: integrar YOLO

Objetivo:

- tomar frames desde OpenCV
- correr un modelo preentrenado
- dibujar bounding boxes
- confirmar deteccion de la clase `person`

## Etapa 3: logica de presencia

Objetivo:

- si existe al menos una deteccion `person`
- y su confianza supera el umbral
- entonces marcar `persona_detectada = True`

## Etapa 4: estabilizar el estado

Problema real:

- un frame detecta
- otro no
- otro si
- otro no

Respuesta:

- confirmar presencia solo tras varios ciclos positivos
- confirmar ausencia solo despues de varios segundos sin deteccion

## Etapa 5: accion util

Opciones siguientes:

- mostrar `Sala ocupada` o `Sala vacia`
- guardar un log de eventos
- disparar una accion externa
- enviar estado a un backend

## Criterios de validacion inicial

- la camara ve la sala completa
- YOLO detecta personas reales en el angulo elegido
- el estado no parpadea en condiciones normales
- el equipo ejecuta el modelo con rendimiento aceptable
