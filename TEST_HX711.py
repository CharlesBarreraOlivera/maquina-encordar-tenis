# Copyright 2024 <Nombre> <correo@gmail.com>

# HX711 TEST v1.3 https://github.com/
# YouTube Example https://youtu.cl

# Este programa es una prueba independiente de la frecuencia y la deriva del HX711 durante la quietud y genera resultados una vez cada 10 segundos de manera predeterminada.
# Alarma
# HX711 VCC           <-> Raspberry Pi Pico 5V
# HX711 DT/DO/RX/DAT  <-> Raspberry Pi Pico GPIO 26
# HX711 SCK/CK/TX/CLK <-> Raspberry Pi Pico GPIO 27
# HX711 GND           <-> Raspberry Pi Pico GND
# HX711 E+/RED        <-> NJ5(YZC-133) 20KG Red wire
# HX711 E-/BLK        <-> NJ5(YZC-133) 20KG Black wire
# HX711 A+/GRN        <-> NJ5(YZC-133) 20KG Green wire
# HX711 A-/WHT        <-> NJ5(YZC-133) 20KG White wire
# Resultados de la prueba: frecuencia de muestreo superior a 75 Hz

# La deriva durante la quietud es de aproximadamente 0,5 gramos, más de 1 gramo se considera no calificado

# Varios factores pueden afectar significativamente la deriva (deriva del punto cero), entre ellos:
# 1. Un amplificador HX711 de alta calidad: recomiendo usar la versión original de SparkFun por su rendimiento fiable y consistente.
# 2. Una celda de carga estable: este proyecto recomienda encarecidamente la YZC-133 fabricada por NJ5, que ofrece una estabilidad superior a las versiones genéricas.
# 3. Una fuente de alimentación de baja ondulación: proporcionar al HX711 una fuente de alimentación limpia y estable es esencial para minimizar la deriva.

# Este es un programa de prueba para probar la velocidad HX711 y la deriva de tensión en reposo. La configuración predeterminada es generar el resultado cada 10 segundos.
# Método de cableado
# HX711 VCC           <-> Raspberry PICO 5V
# HX711 DT/DO/RX/DAT  <-> Raspberry PICO GPIO 26
# HX711 SCK/CK/TX/CLK <-> Raspberry PICO GPIO 27
# HX711 GND           <-> Raspberry PICO GND
# HX711 E+/RED        <-> NJ5(YZC-133) 20KG RED(紅線) Línea roja
# HX711 E-/BLK        <-> NJ5(YZC-133) 20KG BLACK(黑線) Línea negra
# HX711 A+/GRN        <-> NJ5(YZC-133) 20KG GREEN(綠線) Línea Verde
# HX711 A-/WHT        <-> NJ5(YZC-133) 20KG WHITE(白線) línea blanca
# Resultados de la prueba: REAT (frecuencia de muestreo) por encima de 75 Hz
# La desviación (deriva) es de aproximadamente 0,5 gramos cuando está parado y no está calificada si supera 1 gramo.
#
# Hay muchos factores que afectan el DRIFT (deriva cero), entre ellos principalmente:
# 1. Amplificador HX711 de alta calidad: se recomienda utilizar la versión original enviada por SparkFun, que tiene una calidad estable y confiable.
# 2. Celda de carga estable: este proyecto recomienda enfáticamente el uso de la YZC-133 fabricada por NJ5, que tiene una estabilidad significativamente mejor que otras versiones generales.
# 3. Fuente de alimentación de baja ondulación: proporcionar energía limpia y estable al HX711 es clave para reducir la deriva.

import time, machine
from machine import I2C, Pin

from machine import Pin
from src.hx711 import *

TEST_SECONDS = 1
RED_COLOR = "\033[91m"
RESET_COLOR = "\033[0m"

try:
    hx = hx711(Pin(27), Pin(26))
    hx.set_power(hx711.power.pwr_up)
    hx.set_gain(hx711.gain.gain_128)
    hx.set_power(hx711.power.pwr_down)
    hx711.wait_power_down()
    hx.set_power(hx711.power.pwr_up)
    hx711.wait_settle(hx711.rate.rate_80)
except Exception as e:
    print(f"{RED_COLOR}HX711 INIT ERROR: {e}{RESET_COLOR}")
    sys.exit(1)

print(f"Comiensa la prueba... Por favor espere {TEST_SECONDS} segundos.")
fail_drift = 0
i = 1
while True:
    v0 = []
    rate = 0
    drift = 0
    v0_arr = []
    t0 = time.ticks_ms()
    while True:
        if val := hx.get_value_noblock():
            v0.append(val)
            if (time.ticks_ms() - t0) > (TEST_SECONDS * 1000):
                v0_arr = sorted(v0)
                rate = int(len(v0_arr)/TEST_SECONDS)
                drift = (v0_arr[-1]-v0_arr[0]) / 1000
                print(f"TEST: {i} ({TEST_SECONDS}s)", end=" ")
                
                if rate < 75:
                    print(f"RATE: {rate}Hz {RED_COLOR}FAIL{RESET_COLOR}", end=" ")
                else:
                    print(f"RATE: {rate}Hz PASSED", end=" ")
                
                if drift > 1:
                    fail_drift = fail_drift + 1
                    print(f"DRIFT: {drift:4.2f}G {RED_COLOR}FAIL({fail_drift}/{i}){RESET_COLOR}", end=" ")
    
                else:
                    print(f"DRIFT: {drift:4.2f}G PASSED({fail_drift}/{i})", end=" ")
                
                print(f"V0: {v0_arr[0]}")
                
                i = i + 1
                break
