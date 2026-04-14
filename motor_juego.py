import json
import random

class MotorTrivia:
    def __init__(self, archivo_json):
        self.archivo = archivo_json
        self.preguntas = self.cargar_datos()
        self.historial_preguntas = [] # Para evitar que se repitan rápido

    def cargar_datos(self):
        """Carga el archivo JSON de preguntas."""
        try:
            with open(self.archivo, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print("Error: No se encontró el archivo de preguntas.")
            return {}

    def obtener_pregunta(self, categoria, dificultad_actual=1):
        """
        Busca una pregunta al azar de una categoría y dificultad específica.
        """
        if categoria not in self.preguntas or not self.preguntas[categoria]:
            return None
        
        # Filtramos por dificultad y que no esté en el historial reciente
        opciones_validas = [
            p for p in self.preguntas[categoria] 
            if p['dificultad'] <= dificultad_actual and p['id'] not in self.historial_preguntas
        ]

        if not opciones_validas:
            # Si se acabaron las preguntas nuevas, limpiamos el historial para esa categoría
            self.historial_preguntas = [i for i in self.historial_preguntas if i not in [p['id'] for p in self.preguntas[categoria]]]
            opciones_validas = self.preguntas[categoria]

        pregunta_elegida = random.choice(opciones_validas)
        self.historial_preguntas.append(pregunta_elegida['id'])
        
        # Mezclamos las opciones para que la respuesta correcta no esté siempre en el mismo sitio
        random.shuffle(pregunta_elegida['opciones'])
        
        return pregunta_elegida

# --- PRUEBA RÁPIDA DEL MOTOR ---
if __name__ == "__main__":
    motor = MotorTrivia("preguntas.json")
    # Simulamos que la ruleta cae en 'Historia'
    p = motor.obtener_pregunta("Historia")
    
    if p:
        print(f"Categoría: Historia | Tipo: {p['tipo']}")
        print(f"Pregunta: {p['pregunta']}")
        print(f"Opciones: {p['opciones']}")
        print(f"Respuesta Correcta (para debug): {p['correcta']}")