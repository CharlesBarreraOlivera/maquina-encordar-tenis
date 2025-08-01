# Copyright 2024 <Nombre> <correo@gmail.com>

# TB6600&MOTOR TEST v1.5 https://github.com/
# YouTube Example https://youtube.com

# Este programa es una prueba independiente para verificar si el controlador del motor paso a paso TB6600 y el motor paso a paso 57 funcionan correctamente.
# Datos
# TB6600 DIR- <-> Raspberry Pi Pico GPIO 2
# TB6600 DIR+ <-> Raspberry Pi Pico GPIO 3
# TB6600 PUL- <-> Raspberry Pi Pico GPIO 4
# TB6600 PUL+ <-> Raspberry Pi Pico GPIO 5
# TB6600 A+   <-> MOTOR Cable rojo (como se indica en la etiqueta real)
# TB6600 A-   <-> MOTOR Cable verde (como se indica en la etiqueta real)
# TB6600 B+   <-> MOTOR Cable amarillo (como se indica en la etiqueta real)
# TB6600 B-   <-> MOTOR Cable azul (como se indica en la etiqueta real)
# TB6600 VCC  <-> 19V3A +
# TB6600 GND  <-> 19V3A -
#
# Establecer en modo rápido
# Buena velocidad
# TB6600 SW1  SW2  SW3  SW4  SW5  SW6 
#        OFF  NO   OFF  OFF  OFF  NO

# TB6600 SW1  SW2  SW3  SW4  SW5  SW6 
#        ON   OFF  OFF  OFF  OFF  OFF
#
# Resultados de la prueba: El motor paso a paso ¿? girará una vuelta completa en el sentido de las agujas del reloj y luego una vuelta completa en el sentido contrario a las agujas del reloj.

# Este es un programa para probar si el controlador del motor paso a paso TB6600 y el motor paso a paso ¿? son normales.
# Método de cableado
# TB6600 DIR- <-> Raspberry PICO GPIO 2
# TB6600 DIR+ <-> Raspberry PICO GPIO 3
# TB6600 PUL- <-> Raspberry PICO GPIO 4
# TB6600 PUL+ <-> Raspberry PICO GPIO 5
# TB6600 A+   <-> MOTOR RED Línea roja (sujeta a marcación real)
# TB6600 A-   <-> MOTOR GREEN Línea Verde (sujeta a las marcas reales)
# TB6600 B+   <-> MOTOR YELLOW Línea amarilla (sujeta a marcado real)
# TB6600 B-   <-> MOTOR BLUE Línea Azul (sujeta a marcas reales)
# TB6600 VCC  <-> 19V3A +
# TB6600 GND  <-> 19V3A -
#
# Establecer en modo rápido
# TB6600 SW1  SW2  SW3  SW4  SW5  SW6 
#        ON   OFF  OFF  OFF  OFF  OFF
#
# Resultados de la prueba: El motor paso a paso ¿? girará un círculo hacia adelante y luego un círculo hacia atrás.

import time
import machine
from machine import Pin

MOTOR_SPEED = 100    # Microsegundos

DIR_POS = machine.Pin(3, machine.Pin.OUT)  # DIR+
DIR_NEG = machine.Pin(2, machine.Pin.OUT)  # DIR-
PUL_POS = machine.Pin(5, machine.Pin.OUT)  # PUL+
PUL_NEG = machine.Pin(4, machine.Pin.OUT)  # PUL-

def set_direction(forward=True):
    if forward:
        DIR_POS.value(1)
        DIR_NEG.value(0)
    else:
        DIR_POS.value(0)
        DIR_NEG.value(1)

def step_once(delay_us):
    PUL_POS.value(1)
    PUL_NEG.value(0)
    time.sleep_us(delay_us)
    PUL_POS.value(0)
    PUL_NEG.value(1)
    time.sleep_us(delay_us)

def forward(delay, steps):
    print("Hacia Adelante")
    set_direction(False)
    for _ in range(steps):
        step_once(delay)

def backward(delay, steps):
    print("Hacia Atrás")
    set_direction(True)
    for _ in range(steps):
        step_once(delay)

backward(MOTOR_SPEED, 1600)
time.sleep(1)
forward(MOTOR_SPEED, 1600)
