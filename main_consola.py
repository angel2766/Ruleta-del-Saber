import random
import time
from motor_juego import MotorTrivia
from jugador import GestorJugador

def jugar():
    motor = MotorTrivia("preguntas.json")
    jugador = GestorJugador()
    
    print("¡Bienvenido a la Ruleta del Saber!")
    
    while jugador.esta_vivo():
        jugador.mostrar_stats()
        
        # Simulamos que la ruleta cae en Historia
        # (Más adelante esto será aleatorio con una animación)
        categorias = ["Historia", "Ciencia", "Tecnología", "Arte", "Geografía", "Entretenimiento"]
        cat_aleatoria = random.choice(categorias)
        pregunta = motor.obtener_pregunta(cat_aleatoria)
        print(f"\n--- LA RULETA GIRA Y CAE EN: {cat_aleatoria} ---")
        
        if not pregunta:
            print("Te has quedado sin preguntas en esta categoría.")
            break

        print(f"PREGUNTA: {pregunta['pregunta']}")
        
        for i, opcion in enumerate(pregunta['opciones']):
            print(f"{i+1}. {opcion}")

        # Medimos el tiempo de respuesta
        inicio = time.time()
        respuesta = input("\nElige el número de la opción correcta: ")
        fin = time.time()
        
        tiempo_total = fin - inicio
        
        try:
            opcion_elegida = pregunta['opciones'][int(respuesta) - 1]
            
            if opcion_elegida == pregunta['correcta']:
                print(f"¡Correcto! Tardaste {tiempo_total:.2f} segundos.")
                jugador.registrar_acierto(tiempo_total)
            else:
                print(f"Incorrecto. La respuesta era: {pregunta['correcta']}")
                jugador.registrar_fallo()
        except:
            print("Entrada no válida. Pierdes vida por no prestar atención.")
            jugador.registrar_fallo()

    print("\n--- JUEGO TERMINADO ---")
    print(f"Puntaje Final: {jugador.puntos} | Rango Alcanzado: {jugador.ranking}")

if __name__ == "__main__":
    jugar()