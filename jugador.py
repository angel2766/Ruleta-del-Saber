class GestorJugador:
    def __init__(self):
        self.puntos = 0
        self.vidas = 3
        self.racha = 0
        self.ranking = "Novato"
        self.record = 0

    def registrar_acierto(self, tiempo_respuesta):
        """Calcula puntos y bonificaciones por acierto."""
        puntos_ganados = 5
        
        # Bono de rapidez (< 5 segundos)
        if tiempo_respuesta < 5:
            puntos_ganados += 2
            print("¡Bono de rapidez! +2 pts")

        self.puntos += puntos_ganados
        self.racha += 1
        
        # Bono por racha (Cada 5 aciertos)
        if self.racha % 5 == 0:
            self.puntos += 10
            print(f"¡Racha de {self.racha}! Bono de +10 pts")

        self.actualizar_ranking()

    def registrar_fallo(self):
        """Penaliza al jugador por error."""
        self.vidas -= 1
        self.racha = 0
        
        # Nueva lógica de penalización
        puntos_a_restar = 2
        if self.puntos >= puntos_a_restar:
            self.puntos -= puntos_a_restar
        else:
            self.puntos = 0 # Evitamos números negativos
            
        print(f"Respuesta incorrecta. -2 pts. Vidas restantes: {self.vidas}")

    def actualizar_ranking(self):
        """Define el rango según el puntaje actual."""
        if self.puntos > 1500:
            self.ranking = "Genio"
        elif self.puntos > 500:
            self.ranking = "Erudito"
        elif self.puntos > 100:
            self.ranking = "Aprendiz"
        else:
            self.ranking = "Novato"

    def esta_vivo(self):
        return self.vidas > 0

    def mostrar_stats(self):
        print(f"\n--- ESTADO DEL JUGADOR ---")
        print(f"Puntos: {self.puntos} | Vidas: {self.vidas}")
        print(f"Racha Actual: {self.racha} | Rango: {self.ranking}")
        print(f"--------------------------\n")