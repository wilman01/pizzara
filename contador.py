import time
import sys

def contador_regresivo(minutos):
    """
    Realiza una cuenta regresiva desde el número de minutos especificado.
    
    Argumentos:
        minutos (int): La cantidad de minutos para el contador.
    """
    # Convierte los minutos a segundos
    segundos_totales = minutos * 60
    
    print(f"⏳ **Iniciando contador regresivo de {minutos} minutos...**")

    # Bucle principal de la cuenta regresiva
    while segundos_totales > 0:
        # Calcula minutos y segundos para la visualización
        min_restantes = segundos_totales // 60
        sec_restantes = segundos_totales % 60
        
        # Formato del tiempo (MM:SS)
        tiempo_formato = f"{min_restantes:02d}:{sec_restantes:02d}"
        
        # Muestra el tiempo restante en la misma línea de la consola
        # '\r' (retorno de carro) mueve el cursor al inicio de la línea
        sys.stdout.write(f"\rTiempo restante: {tiempo_formato}")
        sys.stdout.flush() # Asegura que la salida se muestre inmediatamente
        
        # Pausa la ejecución por 1 segundo
        time.sleep(1)
        
        # Decrementa el contador
        segundos_totales -= 1
        
    print("\rTiempo restante: 00:00")
    print("🔔 **¡Tiempo terminado!** El contador de 45 minutos ha finalizado. 🎉")

# Ejecución de la función con 45 minutos
if __name__ == "__main__":
    contador_regresivo(45)