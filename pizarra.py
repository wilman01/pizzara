import tkinter as tk
from tkinter import PhotoImage
from time import time
import os
import sys
from PIL import Image, ImageTk 

# =========================================================
# FUNCIÓN CLAVE PARA PYINSTALLER
# =========================================================
def resource_path(relative_path):
    """Obtiene la ruta absoluta del recurso, compatible con PyInstaller.
    Nota: Para ejecutar localmente, 'background.png' debe estar en el mismo directorio.
    """
    try:
        # Si está empaquetado por PyInstaller
        base_path = sys._MEIPASS
    except Exception:
        # Si se ejecuta de forma normal
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# =========================================================
# CLASE 1: VENTANA DE CONTROL
# =========================================================
class ControlPanel:
    def __init__(self, master, app_ref):
        self.master = master
        self.app = app_ref
        
        master.title("Control de Pizarra")
        # Aumentamos la altura para acomodar el nuevo botón de reinicio completo
        master.geometry("400x280") 
        master.attributes('-topmost', True) # Siempre visible
        
        self.frame_controles = tk.Frame(master, bg="lightgray")
        self.frame_controles.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- Fila 1: Control de Visualización y Cierre ---
        frame_visualizacion = tk.Frame(self.frame_controles, bg="lightgray")
        frame_visualizacion.pack(pady=5)

        self.btn_maximizar = tk.Button(frame_visualizacion, text="🖥️ Full Screen", command=self.app.maximizar_pizarra, font=("Branding-black", 12, "bold"), fg="blue")
        self.btn_maximizar.pack(side=tk.LEFT, padx=5)
        
        self.btn_cerrar = tk.Button(frame_visualizacion, text="❌ Cerrar Pizarra", command=self.cerrar_pizarra, font=("Branding-black", 12, "bold"), fg="red")
        self.btn_cerrar.pack(side=tk.RIGHT, padx=5)
        
        # --- Fila 2: Control de Tiempo y Periodo ---
        frame_tiempo = tk.Frame(self.frame_controles, bg="lightgray")
        frame_tiempo.pack(pady=5)
        
        self.btn_iniciar = tk.Button(frame_tiempo, text="▶️ Iniciar", command=self.app.iniciar_tiempo, font=("Branding-black", 12))
        self.btn_iniciar.pack(side=tk.LEFT, padx=5)
        self.btn_pausar = tk.Button(frame_tiempo, text="⏸️ Pausar", command=self.app.pausar_tiempo, state=tk.DISABLED, font=("Branding-black", 12))
        self.btn_pausar.pack(side=tk.LEFT, padx=5)
        
        # Se ha renombrado el comando a avanzar_periodo y el texto del botón
        self.btn_siguiente_periodo = tk.Button(frame_tiempo, text="Siguiente Periodo", command=self.app.avanzar_periodo, state=tk.DISABLED, font=("Branding-black", 12))
        self.btn_siguiente_periodo.pack(side=tk.LEFT, padx=5)
        
        self.btn_reiniciar_periodo = tk.Button(frame_tiempo, text="Reiniciar", command=self.app.reiniciar_periodo, font=("Branding-black", 12))
        self.btn_reiniciar_periodo.pack(side=tk.LEFT, padx=5)
        
        # --- Fila 3: Control de Marcador ---
        frame_marcador = tk.Frame(self.frame_controles, bg="lightgray")
        frame_marcador.pack(pady=10)
        
        # Local
        tk.Label(frame_marcador, text="Local", bg="lightgray", font=("Branding-black", 10, "bold")).pack(side=tk.LEFT, padx=10)
        self.btn_gol_local = tk.Button(frame_marcador, text="+1", command=self.app.sumar_gol_local, font=("Branding-black", 12))
        self.btn_gol_local.pack(side=tk.LEFT)
        self.btn_restar_local = tk.Button(frame_marcador, text="-1", command=self.app.restar_gol_local, font=("Branding-black", 12))
        self.btn_restar_local.pack(side=tk.LEFT)
        
        # Separador
        tk.Label(frame_marcador, text=" | ", bg="lightgray", font=("Branding-black", 14, "bold")).pack(side=tk.LEFT, padx=10)

        # Visita
        tk.Label(frame_marcador, text="Visita", bg="lightgray", font=("Branding-black", 10, "bold")).pack(side=tk.LEFT, padx=10)
        self.btn_gol_visita = tk.Button(frame_marcador, text="+1", command=self.app.sumar_gol_visita, font=("Branding-black", 12))
        self.btn_gol_visita.pack(side=tk.LEFT)
        self.btn_restar_visita = tk.Button(frame_marcador, text="-1", command=self.app.restar_gol_visita, font=("Branding-black", 12))
        self.btn_restar_visita.pack(side=tk.LEFT)

        # --- Fila 4: Reinicio de Juego Completo (Nueva Función) ---
        frame_reinicio_total = tk.Frame(self.frame_controles, bg="lightgray")
        frame_reinicio_total.pack(pady=10)
        
        self.btn_reiniciar_juego = tk.Button(frame_reinicio_total, 
                                            text="🔄 Reiniciar Juego Completo", 
                                            command=self.app.reiniciar_juego, 
                                            font=("Branding-black", 12, "bold"), 
                                            bg="#ffcccc", # Color de fondo suave
                                            fg="black")
        self.btn_reiniciar_juego.pack(side=tk.LEFT, padx=5)


    def cerrar_pizarra(self):
        """Cierra la ventana principal de la pizarra."""
        self.app.master.destroy()

# =========================================================
# CLASE 2: PIZARRA (Incluye escalado de imagen con PIL)
# =========================================================
class PizarraFutbol:
    def __init__(self, master):
        self.master = master
        
        self.initial_width = 800
        self.initial_height = 600
        # Almacenar la geometría inicial para restauración
        self.original_geometry = f"{self.initial_width}x{self.initial_height}+100+100" 
        
        # Coordenada X asumida para el inicio de una pantalla secundaria
        # Se puede ajustar si se sabe que la pantalla principal es más grande/pequeña.
        self.secondary_screen_offset_x = 2000 
        
        self.master.geometry(self.original_geometry)
        self.master.resizable(True, True) 
        
        self.master.title("Pizarra de Fútbol")
        
        # --- Variables de estado ---
        self.running = False
        self.start_time = 0.0
        self.elapsed_time = 0.0 
        self.match_half = 1 # 1T (Primer Tiempo)
        self.tiempo_str = "00:00"
        self.marcador_local_str = "0"
        self.marcador_visita_str = "0"
        self.tiempo_periodo_str = "1T"
        
        # --- Configuración del Canvas ---
        # Un color azul oscuro para simular un fondo de campo si la imagen falla
        self.canvas = tk.Canvas(master, bg="#006400", highlightthickness=0) 
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Enlace del evento de redimensionamiento
        self.master.bind("<Configure>", self.on_resize)
        
        # IDs de los elementos para futuras actualizaciones
        self.id_periodo = None
        self.id_marcador_local = None
        self.id_marcador_visita = None
        self.id_tiempo = None
        
        # LÓGICA DE LA IMAGEN DE FONDO
        self.background_img_tk = None 
        self.background_img_pil = None 
        try:
            # Cargar la imagen con PIL usando la función compatible con PyInstaller
            path_to_background = resource_path("background.png")
            self.background_img_pil = Image.open(path_to_background) 
        except FileNotFoundError:
            # Advertencia si la imagen no existe
            print("Advertencia: No se encontró 'background.png'. Usando color sólido.")
        except Exception as e:
            print(f"Advertencia: No se pudo cargar la imagen de fondo: {e}. Usando color sólido.")

        self.draw_elements()
        
    def on_resize(self, event):
        """Redibuja los elementos cuando la ventana cambia de tamaño."""
        # Solo actuar si el evento viene de la ventana principal (master)
        if event.widget == self.master:
            self.canvas.delete("all")
            self.draw_elements()
            
    def draw_elements(self):
        """Dibuja y actualiza todos los elementos de la pizarra con el escalado correcto."""
        # Obtiene las dimensiones actuales 
        current_width = self.master.winfo_width()
        current_height = self.master.winfo_height()
        
        # --- Configuración del Escalado para mantener la proporción ---
        base_width = 800
        base_height = 600
        
        # 1. Calcular los factores de escala de ancho y alto
        scale_x = current_width / base_width
        scale_y = current_height / base_height
        
        # 2. Usar el factor de escala más pequeño para mantener la proporción
        scale_factor = min(scale_x, scale_y) 
        
        # 3. Calcular el offset para centrar el contenido
        scaled_content_width = base_width * scale_factor
        scaled_content_height = base_height * scale_factor

        offset_x = (current_width - scaled_content_width) / 2
        offset_y = (current_height - scaled_content_height) / 2

        def ds_x(coord):
            """Escala coordenadas X y aplica offset horizontal."""
            return int(coord * scale_factor + offset_x)
            
        def ds_y(coord):
            """Escala coordenadas Y y aplica offset vertical."""
            return int(coord * scale_factor + offset_y)
        
        def ds_font(size):
            """Escala tamaños de fuente, asegurando un mínimo de 10px."""
            return max(10, int(size * scale_factor))

        # --- Redibujar y ESCALAR la imagen de fondo (se estira para llenar) ---
        if self.background_img_pil:
            try:
                # Escalar la imagen al tamaño actual del canvas (puede que se estire)
                resized_img_pil = self.background_img_pil.resize(
                    (current_width, current_height), Image.LANCZOS)
                self.background_img_tk = ImageTk.PhotoImage(resized_img_pil)
                
                # Dibujar la imagen escalada en el centro
                self.canvas.create_image(current_width / 2, current_height / 2, 
                                         image=self.background_img_tk, tags="background_image")
            except Exception as e:
                print(f"Error al escalar o dibujar la imagen: {e}")

        # --- DIBUJAR Y ACTUALIZAR ELEMENTOS (Usando ds_x, ds_y y ds_font) ---
        
        # Período (1T/2T/FIN)
        self.id_periodo = self.canvas.create_text(ds_x(base_width / 2), ds_y(220), 
                                                 text=self.tiempo_periodo_str, 
                                                 font=("Branding-Black", ds_font(30), "bold"), 
                                                 fill="white", tags="pizarra_item") 
        
        # Marcador Local
        self.id_marcador_local = self.canvas.create_text(ds_x(285), ds_y(300), 
                                                         text=self.marcador_local_str, 
                                                         font=("Branding-Black", ds_font(120), "bold"), 
                                                         fill="white", tags="pizarra_item")
        
        # Marcador Visita
        self.id_marcador_visita = self.canvas.create_text(ds_x(515), ds_y(300), 
                                                          text=self.marcador_visita_str, 
                                                          font=("Branding-Black", ds_font(120), "bold"), 
                                                          fill="white", tags="pizarra_item")
        
        # Cronómetro
        self.id_tiempo = self.canvas.create_text(ds_x(base_width / 2), ds_y(430), 
                                                 text=self.tiempo_str, 
                                                 font=("Branding-Black", ds_font(60), "bold"), 
                                                 fill="white", tags="pizarra_item")


    def maximizar_pizarra(self):
        """Activa/desactiva Full Screen sin bordes, y fuerza el redibujado."""
        global app_control 
        
        if self.master.attributes('-fullscreen'):
            # Vuelve a ventana normal
            self.master.attributes('-fullscreen', False)
            self.master.overrideredirect(False)
            self.master.geometry(self.original_geometry) 
            self.master.resizable(True, True)
            app_control.btn_maximizar.config(text="🖥️ Full Screen")
        else:
            # Pasa a Full Screen
            self.master.overrideredirect(True) # Quita bordes
            # Mueve la ventana (útil para pantallas dobles) y activa fullscreen
            self.master.geometry(f"+{self.secondary_screen_offset_x}+0") 
            self.master.attributes('-fullscreen', True) 
            
            self.master.resizable(False, False)
            app_control.btn_maximizar.config(text="🗗 Restaurar")
        
        # Forzar la actualización y redibujado
        self.master.update() 
        self.canvas.delete("all")
        self.draw_elements()

    # =========================================================
    # MÉTODOS DE LA CLASE (Lógica del Juego)
    # =========================================================
    
    def actualizar_tiempo(self):
        if self.running:
            time_since_start = self.elapsed_time + (time() - self.start_time)
            
            current_minutes_in_half = int(time_since_start // 60)
            seconds = int(time_since_start % 60)

            # Calcula los minutos a mostrar (0-45 para 1T, 45-90 para 2T)
            display_minutes = current_minutes_in_half
            if self.match_half == 2: display_minutes += 45
            
            # Lógica de fin de tiempo (45 minutos por mitad)
            if current_minutes_in_half >= 45: 
                self.detener_automaticamente()
            else:
                self.tiempo_str = f"{display_minutes:02d}:{seconds:02d}"
                self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)
                self.timer = self.master.after(1000, self.actualizar_tiempo)

    def iniciar_tiempo(self):
        global app_control
        if not self.running:
            self.running = True
            self.start_time = time()
            app_control.btn_iniciar.config(state=tk.DISABLED)
            app_control.btn_pausar.config(state=tk.NORMAL)
            app_control.btn_siguiente_periodo.config(state=tk.DISABLED)
            self.actualizar_tiempo()

    def pausar_tiempo(self):
        global app_control
        if self.running:
            self.running = False
            self.elapsed_time += (time() - self.start_time)
            self.master.after_cancel(self.timer)
            app_control.btn_iniciar.config(state=tk.NORMAL)
            app_control.btn_pausar.config(state=tk.DISABLED)
            # El botón 'Siguiente' solo se activa si no es el final del partido
            if self.tiempo_periodo_str != "FIN":
                app_control.btn_siguiente_periodo.config(state=tk.NORMAL)

    def detener_automaticamente(self):
        global app_control
        if self.running:
            self.running = False
            self.elapsed_time += (time() - self.start_time)
            self.master.after_cancel(self.timer)
            
        # Ajustar el tiempo final del periodo
        if self.match_half == 1: 
            self.tiempo_str = "45:00"
        elif self.match_half == 2: 
            self.tiempo_str = "90:00"

        self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)
        app_control.btn_iniciar.config(state=tk.DISABLED)
        app_control.btn_pausar.config(state=tk.DISABLED)
        app_control.btn_siguiente_periodo.config(state=tk.NORMAL)

    def reiniciar_periodo(self):
        global app_control
        if self.running: self.pausar_tiempo()
        
        self.elapsed_time = 0.0
        self.start_time = 0.0 
        
        # Restablecer el tiempo de visualización según el periodo actual
        if self.match_half == 1: self.tiempo_str = "00:00"
        elif self.match_half == 2: self.tiempo_str = "45:00"

        self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)
        app_control.btn_iniciar.config(state=tk.NORMAL)
        app_control.btn_pausar.config(state=tk.DISABLED)
        app_control.btn_siguiente_periodo.config(state=tk.DISABLED)

    # El método siguiente_tiempo ha sido renombrado a avanzar_periodo para mayor claridad
    def avanzar_periodo(self):
        """Avanza el juego al siguiente periodo (1T -> 2T o 2T -> FIN).
           Esta es la función que permite pasar a segundo tiempo o finalizar el partido.
        """
        global app_control
        
        if self.match_half == 1:
            # Transición a 2T (Pasa a segundo tiempo)
            self.match_half = 2
            self.tiempo_periodo_str = "2T"
            self.elapsed_time = 0.0 # Reinicia el tiempo transcurrido para la lógica del 2T
            self.tiempo_str = "45:00" # Muestra 45:00 como inicio del 2T
            app_control.btn_iniciar.config(state=tk.NORMAL) # Listo para iniciar el segundo tiempo
        elif self.match_half == 2:
            # Transición a FIN
            self.tiempo_periodo_str = "FIN"
            self.tiempo_str = "90:00"
            app_control.btn_iniciar.config(state=tk.DISABLED) 
        
        # Actualizar display
        self.canvas.itemconfig(self.id_periodo, text=self.tiempo_periodo_str)
        self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)
        
        # Actualizar estado de botones
        app_control.btn_siguiente_periodo.config(state=tk.DISABLED)
        app_control.btn_pausar.config(state=tk.DISABLED)

    def reiniciar_juego(self):
        """Reinicia el marcador, el tiempo y el período a su estado inicial (0-0, 00:00, 1T)."""
        global app_control
        if self.running: 
            self.pausar_tiempo() # Detiene el temporizador y actualiza los estados de iniciar/pausar

        # 1. Resetear variables de estado
        self.elapsed_time = 0.0
        self.start_time = 0.0 
        self.match_half = 1
        
        self.tiempo_str = "00:00"
        self.marcador_local_str = "0"
        self.marcador_visita_str = "0"
        self.tiempo_periodo_str = "1T"

        # 2. Actualizar elementos de la pizarra
        self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)
        self.canvas.itemconfig(self.id_periodo, text=self.tiempo_periodo_str)
        self.canvas.itemconfig(self.id_marcador_local, text=self.marcador_local_str)
        self.canvas.itemconfig(self.id_marcador_visita, text=self.marcador_visita_str)

        # 3. Actualizar botones del control para permitir un nuevo inicio
        app_control.btn_iniciar.config(state=tk.NORMAL)
        app_control.btn_pausar.config(state=tk.DISABLED)
        app_control.btn_siguiente_periodo.config(state=tk.DISABLED)

    def sumar_gol_local(self):
        current_score = int(self.marcador_local_str)
        self.marcador_local_str = str(current_score + 1)
        self.canvas.itemconfig(self.id_marcador_local, text=self.marcador_local_str)
        
    def restar_gol_local(self):
        current_score = int(self.marcador_local_str)
        if current_score > 0:
            self.marcador_local_str = str(current_score - 1)
            self.canvas.itemconfig(self.id_marcador_local, text=self.marcador_local_str)

    def sumar_gol_visita(self):
        current_score = int(self.marcador_visita_str)
        self.marcador_visita_str = str(current_score + 1)
        self.canvas.itemconfig(self.id_marcador_visita, text=self.marcador_visita_str)
        
    def restar_gol_visita(self):
        current_score = int(self.marcador_visita_str)
        if current_score > 0:
            self.marcador_visita_str = str(current_score - 1)
            self.canvas.itemconfig(self.id_marcador_visita, text=self.marcador_visita_str)
            
# =========================================================
# Ejecución principal
# =========================================================
if __name__ == '__main__':
    # Inicializar la ventana de la pizarra
    root_pizarra = tk.Tk()
    app_pizarra = PizarraFutbol(root_pizarra)
    
    # Crear la ventana de control (Toplevel para una segunda ventana)
    root_control = tk.Toplevel(root_pizarra) 
    app_control = ControlPanel(root_control, app_pizarra)
    
    # Asegura que al cerrar la ventana de control, se cierre también la pizarra.
    root_control.protocol("WM_DELETE_WINDOW", lambda: root_pizarra.destroy())
    
    root_pizarra.mainloop()