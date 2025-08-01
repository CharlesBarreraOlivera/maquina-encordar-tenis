import time

class LcdApi:
    
# Implementa la API para comunicarse con pantallas LCD de caracteres compatibles con HD44780.
# Esta clase solo sabe qué comandos enviar a la pantalla LCD, pero no cómo obtenerlos.
#
# Se espera que una clase derivada implemente las funciones hal_xxx.
#
# Los siguientes nombres de constantes se obtuvieron del archivo de encabezado avrlib lcd.h,
# con los números de bit cambiados a máscaras de bits.
    
    # Conjunto de comandos del controlador LCD HD44780
    LCD_CLR             = 0x01  # DB0: pantalla clara
    LCD_HOME            = 0x02  # DB1: volver a la posición inicial

    LCD_ENTRY_MODE      = 0x04  # DB2: establecer modo de entrada
    LCD_ENTRY_INC       = 0x02  # DB1: incremento
    LCD_ENTRY_SHIFT     = 0x01  # DB0: cambio

    LCD_ON_CTRL         = 0x08  # DB3: Encender la pantalla LCD/cursor
    LCD_ON_DISPLAY      = 0x04  # DB2: encender la pantalla
    LCD_ON_CURSOR       = 0x02  # DB1: activar el cursor
    LCD_ON_BLINK        = 0x01  # DB0: cursor parpadeante

    LCD_MOVE            = 0x10  # DB4: mover cursor/pantalla
    LCD_MOVE_DISP       = 0x08  # DB3: mover pantalla (0-> mover cursor)
    LCD_MOVE_RIGHT      = 0x04  # DB2: mover a la derecha (0-> izquierda)

    LCD_FUNCTION        = 0x20  # DB5: conjunto de funciones
    LCD_FUNCTION_8BIT   = 0x10  # DB4: establecer el modo 8BIT (modo 0->4BIT)
    LCD_FUNCTION_2LINES = 0x08  # DB3: dos líneas (0->una línea)
    LCD_FUNCTION_10DOTS = 0x04  # DB2: fuente 5x10 (fuente 0->5x7)
    LCD_FUNCTION_RESET  = 0x30  # Consulte la sección "Inicialización por instrucción"

    LCD_CGRAM           = 0x40  # DB6: establecer la dirección RAM del CG
    LCD_DDRAM           = 0x80  # DB7: establecer la dirección de RAM DD

    LCD_RS_CMD          = 0
    LCD_RS_DATA         = 1

    LCD_RW_WRITE        = 0
    LCD_RW_READ         = 1

    def __init__(self, num_lines, num_columns):
        self.num_lines = num_lines
        if self.num_lines > 4:
            self.num_lines = 4
        self.num_columns = num_columns
        if self.num_columns > 40:
            self.num_columns = 40
        self.cursor_x = 0
        self.cursor_y = 0
        self.implied_newline = False
        self.backlight = True
        self.display_off()
        self.backlight_on()
        self.clear()
        self.hal_write_command(self.LCD_ENTRY_MODE | self.LCD_ENTRY_INC)
        self.hide_cursor()
        self.display_on()

    def clear(self):
        # Borra la pantalla LCD y mueve el cursor a la esquina superior izquierda
        self.hal_write_command(self.LCD_CLR)
        self.hal_write_command(self.LCD_HOME)
        self.cursor_x = 0
        self.cursor_y = 0

    def show_cursor(self):
        # Hace que el cursor se haga visible
        self.hal_write_command(self.LCD_ON_CTRL | self.LCD_ON_DISPLAY |
                               self.LCD_ON_CURSOR)

    def hide_cursor(self):
        # Hace que el cursor quede oculto
        self.hal_write_command(self.LCD_ON_CTRL | self.LCD_ON_DISPLAY)

    def blink_cursor_on(self):
        # Enciende el cursor y lo hace parpadear.
        self.hal_write_command(self.LCD_ON_CTRL | self.LCD_ON_DISPLAY |
                               self.LCD_ON_CURSOR | self.LCD_ON_BLINK)

    def blink_cursor_off(self):
        # Enciende el cursor y hace que no parpadee (es decir, que quede fijo)
        self.hal_write_command(self.LCD_ON_CTRL | self.LCD_ON_DISPLAY |
                               self.LCD_ON_CURSOR)

    def display_on(self):
        # Enciende (es decir, deja en blanco) la pantalla LCD
        self.hal_write_command(self.LCD_ON_CTRL | self.LCD_ON_DISPLAY)

    def display_off(self):
        # Apaga (es decir, deja en blanco) la pantalla LCD
        self.hal_write_command(self.LCD_ON_CTRL)

    def backlight_on(self):
        # Enciende la luz de fondo.
        
        # Este no es realmente un comando LCD, pero algunos módulos tienen luz de fondo.
        # controles, por lo que esto permite que el hal pase a través del comando.
        self.backlight = True
        self.hal_backlight_on()

    def backlight_off(self):
        # Apaga la luz de fondo.

        # Este no es realmente un comando LCD, pero algunos módulos tienen luz de fondo.
        # controles, por lo que esto permite que el hal pase a través del comando.
        self.backlight = False
        self.hal_backlight_off()

    def move_to(self, cursor_x, cursor_y):
        # Mueve la posición del cursor a la posición indicada. El cursor.
        # La posición se basa en cero (es decir, cursor_x == 0 indica la primera columna).
        self.cursor_x = cursor_x
        self.cursor_y = cursor_y
        addr = cursor_x & 0x3f
        if cursor_y & 1:
            addr += 0x40    # Las líneas 1 y 3 suman 0x40
        if cursor_y & 2:    # Las líneas 2 y 3 suman el número de columnas
            addr += self.num_columns
        self.hal_write_command(self.LCD_DDRAM | addr)

    def addr_cursor(self):
        return(self.cursor_x, self.cursor_y)

    def putchar(self, char):
        # Escribe el carácter indicado en la pantalla LCD en el cursor actual.
        # posición y avanza el cursor una posición.
        if char == '\n':
            if self.implied_newline:
                # self.implied_newline significa que avanzamos debido a una envoltura,
                # Entonces, si recibimos una nueva línea justo después, la ignoramos.
                pass
            else:
                self.cursor_x = self.num_columns
        else:
            self.hal_write_data(ord(char))
            self.cursor_x += 1
        if self.cursor_x >= self.num_columns:
            self.cursor_x = 0
            self.cursor_y += 1
            self.implied_newline = (char != '\n')
        if self.cursor_y >= self.num_lines:
            self.cursor_y = 0
        self.move_to(self.cursor_x, self.cursor_y)

    def putstr(self, string):
        # Escribe la cadena indicada en la pantalla LCD en el cursor actual.
        # posición y avanza la posición del cursor apropiadamente.
        for char in string:
            self.putchar(char)

    def custom_char(self, location, charmap):
        # Escribe un personaje en una de las 8 ubicaciones CGRAM disponibles.
        # como chr(0) a través de chr(7).
        location &= 0x7
        self.hal_write_command(self.LCD_CGRAM | (location << 3))
        self.hal_sleep_us(40)
        for i in range(8):
            self.hal_write_data(charmap[i])
            self.hal_sleep_us(40)
        self.move_to(self.cursor_x, self.cursor_y)

    def hal_backlight_on(self):
        # Permite que la capa hal encienda la luz de fondo.
        # Si se desea, una clase HAL derivada implementará esta función.
        pass

    def hal_backlight_off(self):
        # Permite que la capa HAL apague la retroiluminación.
        # Si se desea, una clase HAL derivada implementará esta función.
        pass

    def hal_write_command(self, cmd):
        # Escribe un comando en la pantalla LCD.
        # Se espera que una clase HAL derivada implemente esta función.
        raise NotImplementedError

    def hal_write_data(self, data):
        # Escribir datos en la pantalla LCD.
        # Se espera que una clase HAL derivada implemente esta función.
        raise NotImplementedError

    def hal_sleep_us(self, usecs):
        # Invernar durante un tiempo (expresado en microsegundos).
        time.sleep_us(usecs)
