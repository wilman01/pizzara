import time
import sys

def contador_progresivo(minutos_limite):
    """
    Realiza una cuenta progresiva desde 0 hasta el número de minutos especificado.
    
    Argumentos:
        minutos_limite (int): La cantidad máxima de minutos para el contador.
    """
    # El límite de segundos es 45 minutos * 60 segundos/minuto
    segundos_limite = minutos_limite * 60
    
    segundos_transcurridos = 0
    
    print(f"🚀 **Iniciando contador progresivo de 0 a {minutos_limite} minutos...**")

    # Bucle principal de la cuenta progresiva
    while segundos_transcurridos <= segundos_limite:
        # Calcula minutos y segundos para la visualización
        min_actuales = segundos_transcurridos // 60
        sec_actuales = segundos_transcurridos % 60
        
        # Formato del tiempo (MM:SS)
        tiempo_formato = f"{min_actuales:02d}:{sec_actuales:02d}"
        
        # Muestra el tiempo actual en la misma línea de la consola
        # '\r' (retorno de carro) mueve el cursor al inicio de la línea
        sys.stdout.write(f"\rTiempo transcurrido: {tiempo_formato}")
        sys.stdout.flush() # Asegura que la salida se muestre inmediatamente
        
        # Si hemos alcanzado el límite, salimos del bucle después de mostrar 45:00
        if segundos_transcurridos == segundos_limite:
            break
            
        # Pausa la ejecución por 1 segundo
        time.sleep(1)
        
        # Incrementa el contador
        segundos_transcurridos += 1
        
    print("\n✅ **¡Tiempo alcanzado!** El contador ha llegado a 45:00 minutos. 🎉")

# Ejecución de la función con el límite de 45 minutos
if __name__ == "__main__":
    contador_progresivo(45)