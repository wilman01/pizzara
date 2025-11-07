import tkinter as tk
from tkinter import messagebox

# Definición de la clase principal para la aplicación del contador
class TimerApp:
    def __init__(self, master):
        # Configuración de la ventana principal
        self.master = master
        master.title("Contador de 0 a 45 Minutos")
        master.geometry("400x250")
        master.config(bg="#f0f0f0")

        # Variables de estado
        self.total_seconds = 0
        self.is_running = False
        self.timer_id = None
        self.MAX_SECONDS = 45 * 60 # Límite de 45 minutos (2700 segundos)

        # --- Componentes de la GUI ---
        
        # Configuración de estilos
        font_style = ("Helvetica", 48, "bold")
        button_style = ("Helvetica", 14)

        # Etiqueta para mostrar el tiempo (MM:SS)
        self.time_label = tk.Label(master, 
                                   text="00:00", 
                                   font=font_style, 
                                   fg="#333333", 
                                   bg="#ffffff", 
                                   bd=5, 
                                   relief="sunken", 
                                   padx=20, 
                                   pady=10)
        self.time_label.pack(pady=30, padx=20, fill="x")
        
        # Marco contenedor para los botones
        button_frame = tk.Frame(master, bg="#f0f0f0")
        button_frame.pack(pady=10)

        # Botón INICIAR
        self.start_button = tk.Button(button_frame, 
                                      text="Iniciar", 
                                      command=self.start_timer, 
                                      font=button_style, 
                                      bg="#4CAF50", fg="white", 
                                      activebackground="#45A049", 
                                      relief="raised", bd=3)
        self.start_button.grid(row=0, column=0, padx=10, pady=10)

        # Botón PAUSAR
        self.pause_button = tk.Button(button_frame, 
                                      text="Pausar", 
                                      command=self.pause_timer, 
                                      font=button_style, 
                                      bg="#FF9800", fg="white", 
                                      activebackground="#FB8C00", 
                                      relief="raised", bd=3, 
                                      state=tk.DISABLED) # Desactivado inicialmente
        self.pause_button.grid(row=0, column=1, padx=10, pady=10)

        # Botón REINICIAR
        self.reset_button = tk.Button(button_frame, 
                                     text="Reiniciar", 
                                     command=self.reset_timer, 
                                     font=button_style, 
                                     bg="#F44336", fg="white", 
                                     activebackground="#E53935", 
                                     relief="raised", bd=3)
        self.reset_button.grid(row=0, column=2, padx=10, pady=10)

        # Inicializa la visualización
        self.update_display()


    def format_time(self, seconds):
        """Convierte el total de segundos a formato MM:SS."""
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes:02d}:{seconds:02d}"

    def update_display(self):
        """Actualiza la etiqueta del tiempo y maneja el color de fondo."""
        time_str = self.format_time(self.total_seconds)
        self.time_label.config(text=time_str)
        
        # Lógica de color: Amarillo cerca del límite, Rojo al alcanzarlo.
        if self.total_seconds >= self.MAX_SECONDS - 60 and self.total_seconds < self.MAX_SECONDS:
            self.time_label.config(bg="#FFEB3B") # Amarillo
        elif self.total_seconds >= self.MAX_SECONDS:
            self.time_label.config(bg="#F44336", fg="white") # Rojo
        else:
            self.time_label.config(bg="#ffffff", fg="#333333") # Blanco normal

    def run_timer(self):
        """Función recursiva que actualiza el tiempo cada segundo."""
        if not self.is_running or self.total_seconds >= self.MAX_SECONDS:
            # Si se alcanzó el límite de 45:00
            if self.total_seconds >= self.MAX_SECONDS:
                self.is_running = False
                self.pause_button.config(state=tk.DISABLED)
                self.start_button.config(state=tk.DISABLED)
                messagebox.showinfo("Contador Finalizado", "¡El contador ha alcanzado los 45 minutos!")
            return

        self.total_seconds += 1
        self.update_display()
        
        # Programa la próxima llamada en 1000 milisegundos (1 segundo)
        self.timer_id = self.master.after(1000, self.run_timer)


    def start_timer(self):
        """Inicia el proceso del contador."""
        if not self.is_running:
            self.is_running = True
            self.start_button.config(text="Corriendo...", state=tk.DISABLED)
            self.pause_button.config(state=tk.NORMAL)
            self.run_timer()

    def pause_timer(self):
        """Pausa el proceso del contador."""
        if self.is_running:
            self.is_running = False
            self.start_button.config(text="Continuar", state=tk.NORMAL)
            self.pause_button.config(state=tk.DISABLED)
            
            # Cancela la ejecución programada (detiene el bucle)
            if self.timer_id:
                self.master.after_cancel(self.timer_id)
                self.timer_id = None

    def reset_timer(self):
        """Reinicia el contador a 00:00."""
        self.pause_timer() # Asegura que se detenga el bucle
        
        self.total_seconds = 0
        self.is_running = False
        
        # Restablece el estado de los botones
        self.start_button.config(text="Iniciar", state=tk.NORMAL)
        self.pause_button.config(state=tk.DISABLED)
        
        self.update_display()


# Bloque de ejecución principal para iniciar la aplicación
if __name__ == '__main__':
    root = tk.Tk()
    app = TimerApp(root)
    root.mainloop()