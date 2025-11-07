import tkinter as tk
from tkinter import PhotoImage
from time import time

class PizarraFutbol:
    def __init__(self, master):
        self.master = master
        
        # Resolución HD
        self.WIDTH = 1280
        self.HEIGHT = 960 
        self.SCALE_FACTOR = 1.6 
        
        master.title("Pizarra de Fútbol (Minimalista HD)")
        master.geometry(f"{self.WIDTH}x{self.HEIGHT}") 
        master.resizable(False, False)

        # --- Variables de control ---
        self.running = False
        self.start_time = 0.0
        self.elapsed_time = 0.0 
        self.match_half = 1 
        
        # Variables de texto
        self.tiempo_str = "00:00"
        self.marcador_local_str = "0"
        self.marcador_visita_str = "0"
        self.tiempo_periodo_str = "1T"

        # Equipos (los nombres se mantienen en las variables, aunque no se muestren)
        self.nombre_local = "VENEZUELA"
        self.nombre_visita = "CHILE"
        
        # --- Configuración del Canvas ---
        self.canvas = tk.Canvas(master, bg="#3399FF", highlightthickness=0) 
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # LÓGICA DE LA IMAGEN DE FONDO
        try:
            self.background_img = PhotoImage(file="background.png") 
            self.canvas.create_image(self.WIDTH / 2, self.HEIGHT / 2, image=self.background_img)
            
        except tk.TclError:
            print("Advertencia: No se encontró el archivo de imagen 'background.png'. Usando color sólido.")
            
        # Función para escalar una coordenada
        def s(coord):
            return int(coord * self.SCALE_FACTOR)

        # La línea central del marcador está en s(300) = 480 píxeles.

        # ----------------------------------------------------
        # 🟢 AJUSTE DE POSICIÓN: ACERCANDO PERÍODO Y CRONÓMETRO AL MARCADOR
        # ----------------------------------------------------
        
        # 1. Período (1T, 2T, FIN): Subimos la posición (de s(180) a s(220) aproximadamente, manteniendo espacio)
        # s(220) se traduce en 352 píxeles
        self.id_periodo = self.canvas.create_text(self.WIDTH / 2, s(220), text=self.tiempo_periodo_str, 
                                                  font=("Arial", s(30), "bold"), fill="white")
        
        # Marcador local (sigue en s(300))
        self.id_marcador_local = self.canvas.create_text(s(320), s(300), text=self.marcador_local_str, 
                                                        font=("Arial", s(120), "bold"), fill="white")
        
        # Guion entre los marcadores (sigue en s(300))
        self.canvas.create_text(self.WIDTH / 2, s(300), text="-", font=("Arial", s(120), "bold"), fill="white")
        
        # Marcador visita (sigue en s(300))
        self.id_marcador_visita = self.canvas.create_text(s(480), s(300), text=self.marcador_visita_str, 
                                                         font=("Arial", s(120), "bold"), fill="white")
        
        # 2. Tiempo (Cronómetro): Subimos la posición (de s(420) a s(380) aproximadamente)
        # s(380) se traduce en 608 píxeles
        self.id_tiempo = self.canvas.create_text(self.WIDTH / 2, s(410), text=self.tiempo_str, 
                                                 font=("Arial", s(60), "bold"), fill="white")
        
        # --- Controles (mantienen su posición inferior de la ventana) ---
        self.frame_controles = tk.Frame(master, bg="lightgray")
        self.frame_controles.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        
        self.btn_iniciar = tk.Button(self.frame_controles, text="Iniciar", command=self.iniciar_tiempo, font=("Arial", 12))
        self.btn_iniciar.pack(side=tk.LEFT, padx=5)
        self.btn_pausar = tk.Button(self.frame_controles, text="Pausar", command=self.pausar_tiempo, state=tk.DISABLED, font=("Arial", 12))
        self.btn_pausar.pack(side=tk.LEFT, padx=5)
        self.btn_reiniciar_periodo = tk.Button(self.frame_controles, text="Reiniciar Periodo", command=self.reiniciar_periodo, font=("Arial", 12))
        self.btn_reiniciar_periodo.pack(side=tk.LEFT, padx=5)
        self.btn_siguiente_periodo = tk.Button(self.frame_controles, text="Siguiente Tiempo", command=self.siguiente_tiempo, state=tk.DISABLED, font=("Arial", 12))
        self.btn_siguiente_periodo.pack(side=tk.LEFT, padx=5)
        self.btn_restar_local = tk.Button(self.frame_controles, text="-1 Local", command=self.restar_gol_local, font=("Arial", 12))
        self.btn_restar_local.pack(side=tk.RIGHT, padx=5)
        self.btn_gol_local = tk.Button(self.frame_controles, text="+1 Local", command=self.sumar_gol_local, font=("Arial", 12))
        self.btn_gol_local.pack(side=tk.RIGHT, padx=5)
        self.btn_restar_visita = tk.Button(self.frame_controles, text="-1 Visita", command=self.restar_gol_visita, font=("Arial", 12))
        self.btn_restar_visita.pack(side=tk.RIGHT, padx=5)
        self.btn_gol_visita = tk.Button(self.frame_controles, text="+1 Visita", command=self.sumar_gol_visita, font=("Arial", 12))
        self.btn_gol_visita.pack(side=tk.RIGHT, padx=5)


    # =========================================================
    #          MÉTODOS DE LA CLASE (EL CORE DE LA PIZARRA)
    # =========================================================

    def actualizar_tiempo(self):
        if self.running:
            time_since_start = self.elapsed_time + (time() - self.start_time)
            display_minutes = int(time_since_start // 60)
            if self.match_half == 2: 
                display_minutes += 45
            
            seconds = int(time_since_start % 60)

            if (self.match_half == 1 and display_minutes >= 45) or \
               (self.match_half == 2 and display_minutes >= 90):
                self.detener_automaticamente()
            else:
                self.tiempo_str = f"{display_minutes:02d}:{seconds:02d}"
                self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)
                self.timer = self.master.after(1000, self.actualizar_tiempo)

    def iniciar_tiempo(self):
        if not self.running:
            self.running = True
            self.start_time = time()
            self.btn_iniciar.config(state=tk.DISABLED)
            self.btn_pausar.config(state=tk.NORMAL)
            self.btn_siguiente_periodo.config(state=tk.DISABLED)
            self.actualizar_tiempo()

    def pausar_tiempo(self):
        if self.running:
            self.running = False
            self.elapsed_time += (time() - self.start_time)
            self.master.after_cancel(self.timer)
            self.btn_iniciar.config(state=tk.NORMAL)
            self.btn_pausar.config(state=tk.DISABLED)
            self.btn_siguiente_periodo.config(state=tk.NORMAL)

    def detener_automaticamente(self):
        if self.running:
            self.running = False
            self.elapsed_time += (time() - self.start_time)
            self.master.after_cancel(self.timer)
            
        if self.match_half == 1:
            self.tiempo_str = "45:00"
        elif self.match_half == 2:
            self.tiempo_str = "90:00"

        self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)

        self.btn_iniciar.config(state=tk.DISABLED)
        self.btn_pausar.config(state=tk.DISABLED)
        self.btn_siguiente_periodo.config(state=tk.NORMAL)

    def reiniciar_periodo(self):
        if self.running:
            self.pausar_tiempo()
        
        self.elapsed_time = 0.0
        self.start_time = 0.0 
        
        if self.match_half == 1:
            self.tiempo_str = "00:00"
        elif self.match_half == 2:
            self.tiempo_str = "45:00"

        self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)

        self.btn_iniciar.config(state=tk.NORMAL)
        self.btn_pausar.config(state=tk.DISABLED)
        self.btn_siguiente_periodo.config(state=tk.DISABLED)

    def siguiente_tiempo(self):
        if self.match_half == 1:
            self.match_half = 2
            self.tiempo_periodo_str = "2T"
            self.elapsed_time = 0.0 
            self.tiempo_str = "45:00" 
        else:
            self.tiempo_periodo_str = "FIN"
            self.tiempo_str = "90:00"
            
        self.canvas.itemconfig(self.id_periodo, text=self.tiempo_periodo_str)
        self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)

        self.btn_iniciar.config(state=tk.NORMAL)
        self.btn_siguiente_periodo.config(state=tk.DISABLED)
        self.btn_pausar.config(state=tk.DISABLED)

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


# --- Ejecución principal ---
if __name__ == '__main__':
    root = tk.Tk()
    app = PizarraFutbol(root)
    root.mainloop()