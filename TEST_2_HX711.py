import RPi.GPIO as GPIO
import time
from hx711 import HX711

# --- Configuración de pines ---
# Conecta el pin DT (Data) del HX711 a este pin GPIO de la Raspberry Pi
DOUT_PIN = 27  # Por ejemplo, GPIO 5 (pin 29 físico en RPi 3/4)
# Conecta el pin SCK (Clock) del HX711 a este pin GPIO de la Raspberry Pi
PD_SCK_PIN = 26  # Por ejemplo, GPIO 6 (pin 31 físico en RPi 3/4)

# --- Configuración de la celda de carga ---
# Puedes ajustar el factor de escala (scale) después de la calibración.
# Este valor convierte las lecturas crudas a unidades de peso (gramos, kg, etc.).
# Un valor inicial de 1 será solo para ver las lecturas crudas.
# La ganancia (gain) puede ser 128 (canal A), 64 (canal A) o 32 (canal B).
# 128 es el más común para el canal A.
CALIBRATION_FACTOR = -20000 # Un valor negativo es común si la lectura disminuye con el peso
                            # Este valor debe ser determinado por calibración.


def cleanAndExit():
    """Limpia los pines GPIO y sale del programa."""
    print("\nSaliendo del programa y limpiando GPIO...")
    GPIO.cleanup()
    print("¡GPIO limpio!")
    exit()

def calibrate_load_cell(hx):
    """
    Función para calibrar la celda de carga.
    Requiere que coloques un peso conocido en la celda.
    """
    print("\n--- INICIANDO CALIBRACIÓN ---")
    print("Asegúrate de que no haya peso en la celda de carga.")
    input("Presiona ENTER para tarar la celda...")
    hx.tare()
    print("Celda de carga tarada.")

    print("\nAhora, coloca un peso conocido en la celda de carga.")
    known_weight_str = input("Introduce el peso conocido en gramos (ej. 1000 para 1kg): ")
    try:
        known_weight = float(known_weight_str)
    except ValueError:
        print("Peso inválido. Usando un peso conocido por defecto de 1000g.")
        known_weight = 1000.0

    input(f"Presiona ENTER una vez que el peso de {known_weight}g esté estable en la celda...")

    # Realiza varias lecturas para obtener un promedio estable
    num_readings = 10
    raw_values = []
    for _ in range(num_readings):
        val = hx.get_raw_data_mean()
        raw_values.append(val)
        time.sleep(0.1) # Pequeña pausa para estabilidad
    
    avg_raw_value = sum(raw_values) / len(raw_values)
    print(f"Lectura promedio con peso conocido: {avg_raw_value}")

    # Calcula el factor de escala
    # factor_escala = (lectura_con_peso - lectura_tarada) / peso_conocido
    # La librería hx711 ya maneja la tara internamente, por lo que podemos usar la lectura cruda directamente
    # que representa la diferencia desde la tara.
    # El valor raw_value_with_weight ya está "tarado" si usamos hx.get_raw_data_mean() después de tare().
    # Si get_raw_data_mean() es la lectura *después* de tare, entonces esa es la "diferencia".
    # Pero generalmente, hx.set_scale() se usa con el valor bruto y el peso.
    # Vamos a usar el método set_scale de la librería que simplifica esto.

    # Obtén una lectura neta (después de tarar)
    net_reading = hx.get_weight_mean() # Obtiene el valor después de tarar, pero con el factor de escala actual (que es 1 al principio)
    
    # Para calibrar, necesitamos la lectura RAW *después* de tarar y con el peso.
    # La forma más directa es: (lectura_bruta_con_peso - lectura_bruta_sin_peso) / peso_conocido
    # La librería HX711 tiene un método `set_scale` que funciona bien con la relación
    # de (lectura_cruda_actual - offset) / factor_de_escala = peso.
    # Entonces, para establecer el factor de escala:
    # `hx.set_scale(lectura_con_peso_conocido / peso_conocido)`
    # Donde lectura_con_peso_conocido es el valor *bruto* obtenido con el peso, después de haber tarado.

    print("Calculando factor de escala...")
    # Para la calibración, necesitamos una lectura *sin* el factor de escala aplicado.
    # Vamos a obtener un valor raw y luego calcular el factor.
    # La librería `hx711` a menudo simplifica esto con `set_scale(value_at_known_weight / known_weight)`.
    # O, puedes obtener el valor bruto actual después de la tara (que será 0 si está tarado y no hay peso),
    # luego añadir peso y ver el cambio en el valor bruto.
    
    # Después de tarar, el valor bruto en el HX711 representa el "cambio" desde la tara.
    # Entonces, si pones un peso conocido, el valor bruto actual debería ser proporcional a ese peso.
    # Vamos a obtener una lectura neta después de haber tarado, que es lo que la librería da como "peso"
    # cuando el factor de escala es 1 (o el valor bruto si el offset es 0).
    
    # La forma más sencilla con esta librería es establecer el offset primero (tarar),
    # luego poner un peso conocido y usar `set_scale` con el valor bruto actual y el peso conocido.
    
    # Volvemos a leer valores brutos después de la tara y con el peso
    raw_value_with_known_weight = hx.get_raw_data_mean(num_readings=10)
    
    # Calcula el factor de escala:
    # Esto es el "número de unidades crudas por unidad de peso"
    # Por ejemplo, si 1000g te da un cambio de 200000 unidades crudas, el factor sería 200000/1000 = 200.
    # La librería `hx711` requiere que el factor de escala sea el valor por el que se DIVIDEN las lecturas brutas
    # para obtener el peso. Entonces, si la lectura bruta es `X` y el peso es `Y`, `X / scale = Y`.
    # Por lo tanto, `scale = X / Y`.
    
    if known_weight != 0:
        calculated_scale = raw_value_with_known_weight / known_weight
        hx.set_scale(calculated_scale)
        print(f"Factor de escala calculado: {calculated_scale}")
        print("Calibración completada. Puedes usar este factor en tu código principal.")
        return calculated_scale
    else:
        print("El peso conocido no puede ser cero. Calibración fallida.")
        return CALIBRATION_FACTOR # Retorna el valor por defecto si falla


def main():
    try:
        GPIO.setmode(GPIO.BCM)  # Usar numeración de pines BCM
        hx = HX711(dout_pin=DOUT_PIN, pd_sck_pin=PD_SCK_PIN)

        # Restablecer el HX711 (opcional, pero buena práctica)
        hx.reset()

        # Establecer la ganancia (128 es común para el canal A)
        hx.set_gain(128)

        # --- Calibración inicial (si es la primera vez o necesitas recalibrar) ---
        # Si ya conoces tu factor de escala de una calibración previa,
        # puedes comentarla y usar CALIBRATION_FACTOR directamente.
        # Por ejemplo: hx.set_scale(CALIBRATION_FACTOR)
        
        # Opcional: Ejecutar la calibración
        # Si la ejecutas, el valor devuelto se asignará a CALIBRATION_FACTOR para esta sesión.
        global CALIBRATION_FACTOR # Permite modificar la variable global
        CALIBRATION_FACTOR = calibrate_load_cell(hx)
        hx.set_scale(CALIBRATION_FACTOR)


        print("\n--- INICIANDO LECTURAS ---")
        print("Presiona Ctrl+C para salir.")

        while True:
            # Obtener el peso promedio después de tarar y aplicar el factor de escala
            # Puedes ajustar num_measures para un promedio más estable (más lento) o más rápido (menos estable)
            weight = hx.get_weight_mean(num_measures=15)
            
            # Ajusta esto si tu celda de carga arroja valores negativos para peso
            # Si al colocar peso el valor se vuelve más negativo, multiplica por -1 o invierte tu factor de escala.
            # print(f"Peso: {weight:.2f} gramos") # Ajusta la unidad según tu calibración
            
            # Para algunas celdas y configuraciones, el peso puede ser negativo.
            # Puedes abs() si siempre esperas un valor positivo, o ajustar el CALIBRATION_FACTOR a negativo.
            print(f"Peso: {weight:.2f} gramos")

            time.sleep(0.5) # Espera medio segundo entre lecturas

    except KeyboardInterrupt:
        cleanAndExit()
    except Exception as e:
        print(f"Ocurrió un error: {e}")
        cleanAndExit()

if __name__ == "__main__":
    main()