from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER

def generar_documento_pro():
    archivo_pdf = "Documentacion_Tecnica_Ruleta.pdf"
    doc = SimpleDocTemplate(archivo_pdf, pagesize=LETTER)
    styles = getSampleStyleSheet()
    
    # Estilos Personalizados
    estilo_titulo = ParagraphStyle('Titulo', parent=styles['Title'], fontSize=22, spaceAfter=20, textColor=colors.HexColor("#1E1E32"))
    estilo_h1 = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=16, spaceBefore=15, spaceAfter=10, textColor=colors.HexColor("#2E8B57"))
    estilo_h2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=13, spaceBefore=10, spaceAfter=8, textColor=colors.HexColor("#4682B4"))
    estilo_texto = ParagraphStyle('Texto', parent=styles['BodyText'], fontSize=10, leading=14, alignment=TA_JUSTIFY)
    estilo_code = ParagraphStyle('Code', parent=styles['Code'], fontSize=9, leftIndent=20, textColor=colors.HexColor("#333333"), backColor=colors.HexColor("#F4F4F4"))

    story = []

    # --- PORTADA ---
    story.append(Spacer(1, 100))
    story.append(Paragraph("PROYECTO: RULETA DEL SABER", estilo_titulo))
    story.append(Paragraph("Documentación Técnica de Ingeniería de Software", estilo_h1))
    story.append(Spacer(1, 50))
    story.append(Paragraph("<b>Área:</b> Ingeniería en Informática", estilo_texto))
    story.append(Paragraph("<b>Stack Tecnológico:</b> Python 3.10+, Pygame, JSON", estilo_texto))
    story.append(Paragraph("<b>Versión:</b> 1.0 (MVP)", estilo_texto))
    story.append(PageBreak())

    # --- SECCIÓN 1: ARQUITECTURA ---
    story.append(Paragraph("1. Arquitectura y Estructura del Sistema", estilo_h1))
    story.append(Paragraph(
        "El sistema se basa en un patrón de diseño desacoplado donde la lógica de negocio, "
        "la gestión de datos y la interfaz de usuario operan de forma independiente.", estilo_texto
    ))
    story.append(Spacer(1, 10))

    data_arch = [
        ["Módulo", "Responsabilidad Técnica"],
        ["main_gui.py", "Gestor de la Máquina de Estados (FSM) y Renderizado."],
        ["motor_juego.py", "Abstracción de la capa de datos (I/O del JSON)."],
        ["jugador.py", "Controlador de lógica de usuario y reglas de negocio."],
        ["preguntas.json", "Base de datos NoSQL estructurada."]
    ]
    tabla_arch = Table(data_arch, colWidths=[120, 330])
    tabla_arch.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2E8B57")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(tabla_arch)

    # --- SECCIÓN 2: LÓGICA MATEMÁTICA ---
    story.append(Paragraph("2. Lógica Algorítmica y Física", estilo_h1))
    story.append(Paragraph("2.1 Simulación de Fricción", estilo_h2))
    story.append(Paragraph(
        "La ruleta emula un comportamiento físico mediante un decremento exponencial de la velocidad angular. "
        "En cada cuadro (60 FPS), la velocidad se multiplica por un coeficiente de fricción (0.985), "
        "asegurando un frenado suave y realista.", estilo_texto
    ))
    story.append(Paragraph("Fórmula: V(t) = V(t-1) * 0.985", estilo_code))

    story.append(Paragraph("2.2 Cálculo de Colisión Angular", estilo_h2))
    story.append(Paragraph(
        "Para determinar la categoría ganadora, se normaliza el ángulo actual mediante el operador módulo 360 "
        "y se ajusta respecto al offset del puntero (90°). El índice resultante se mapea al array de categorías.", estilo_texto
    ))
    story.append(Paragraph("Índice = floor((90 - angulo_total % 360) % 360 / 45)", estilo_code))

    # --- SECCIÓN 3: REGLAS DE NEGOCIO ---
    story.append(Paragraph("3. Reglas de Negocio y Gameplay", estilo_h1))
    story.append(Paragraph(
        "El sistema de puntuación está diseñado para incentivar el acierto rápido y penalizar el error "
        "sin comprometer la jugabilidad temprana.", estilo_texto
    ))
    
    data_reglas = [
        ["Evento", "Efecto en Puntos", "Efecto en Salud"],
        ["Respuesta Correcta", "+5 puntos (base)", "Sin cambios"],
        ["Bono de Rapidez", "x1.5 multiplicador", "Sin cambios"],
        ["Respuesta Incorrecta", "-2 puntos", "-1 Vida"],
        ["Casilla 'Pierde Turno'", "-2 puntos", "-1 Vida"],
        ["Casilla 'Comodín'", "N/A", "Categoría Aleatoria"]
    ]
    tabla_reglas = Table(data_reglas, colWidths=[150, 150, 150])
    tabla_reglas.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#4682B4")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ]))
    story.append(tabla_reglas)

    # --- SECCIÓN 4: ROADMAP ---
    story.append(Paragraph("4. Plan de Desarrollo (Roadmap)", estilo_h1))
    story.append(Paragraph("Tareas prioritarias para el equipo de desarrollo:", estilo_texto))
    
    tareas = [
        "<b>• Sprint 1:</b> Implementación de persistencia de Ranking Global (ranking.json).",
        "<b>• Sprint 2:</b> Integración de assets gráficos (PNG/Sprites) para sustituir primitivas de dibujo.",
        "<b>• Sprint 3:</b> Desarrollo de sistema de niveles (Aumento de dificultad progresiva).",
        "<b>• Sprint 4:</b> Optimización de audio y compilación a binario (.EXE)."
    ]
    for tarea in tareas:
        story.append(Paragraph(tarea, estilo_texto))
        story.append(Spacer(1, 5))

    # FINALIZACIÓN
    doc.build(story)
    print(f"Documento generado exitosamente como: {archivo_pdf}")

if __name__ == "__main__":
    generar_documento_pro()