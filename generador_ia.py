import json
import requests
import re

def generar_preguntas_por_tema(tema, api_key):
    # Usamos el modelo exacto de la documentación que compartiste
    # La versión 'v1beta' suele ser más compatible con los modelos 'flash-lite'
    model_id = "gemini-2.5-flash-lite"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={api_key}"
    
    headers = {
        "Content-Type": "application/json"
    }
    
    # Nombre de archivo basado en el tema
    nombre_archivo = re.sub(r'\W+', '_', tema.lower()) + ".json"
    
    prompt = f"""
    Genera un JSON de trivia sobre el tema: '{tema}'.
    Requisitos técnicos estrictos:
    - 6 categorías, cada una con 3 preguntas.
    - Cada objeto de pregunta DEBE tener: "pregunta", "opciones" (lista de 4), "correcta", "explicacion", "dificultad" (un número del 1 al 3) e "id" (un número único).
    
    Formato: 
    {{
      "NombreCat": [ 
        {{
          "id": 1,
          "pregunta": "..", 
          "opciones": [".."], 
          "correcta": "..", 
          "explicacion": "..",
          "dificultad": 1
        }} 
      ] 
    }}
    "Asegúrate de que los nombres de las categorías sean cortos (máximo 12 caracteres o 2 palabras cortas)."
    Responde ÚNICAMENTE el JSON puro.
    """
    
    data = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "response_mime_type": "application/json"  # Forzamos salida JSON (Structured Output)
        }
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=25)
        
        if response.status_code != 200:
            print(f"Error de API ({response.status_code}): {response.text}")
            return False, None

        res_json = response.json()
        
        # Extraer el contenido de texto
        contenido = res_json['candidates'][0]['content']['parts'][0]['text']
        
        # Limpiar por seguridad (aunque pedimos JSON puro)
        contenido = contenido.replace("```json", "").replace("```", "").strip()
        
        # Validar y guardar
        datos_validados = json.loads(contenido)
        with open(nombre_archivo, "w", encoding='utf-8') as f:
            json.dump(datos_validados, f, ensure_ascii=False, indent=4)
            
        return True, nombre_archivo
        
    except Exception as e:
        print(f"Excepción en el generador: {e}")
        return False, None