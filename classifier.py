import re
from typing import Dict, List, Any

class Classifier:
    def __init__(self):
        self.risk_keywords = [
            "acoso", "discriminación", "amenaza", "fraude", "autolesión", 
            "suicidio", "violencia", "abuso", "hostigamiento", "bullying",
            "agresión", "intimidación", "chantaje", "extorsión"
        ]
        
        self.type_keywords = {
            "rendimiento": ["ventas", "cierre", "metas", "números", "productividad", "aht", "csat", "fcr"],
            "actitud": ["actitud", "motivación", "negativo", "resistencia", "defensivo", "hostil"],
            "personales": ["personal", "familia", "salud", "estrés", "ansiedad", "burnout", "cansancio"],
            "cumplimiento": ["tardanzas", "ausentismo", "normas", "políticas", "procedimiento", "compliance"],
            "habilidades": ["comunicación", "escucha", "técnicas", "producto", "capacitación", "entrenamiento"]
        }
        
    def classify_problem(self, problema: str) -> Dict[str, Any]:
        problema_lower = problema.lower()
        
        # Check for high risk
        riesgo_alto = any(keyword in problema_lower for keyword in self.risk_keywords)
        
        # Classify type
        tipos_detectados = []
        for tipo, keywords in self.type_keywords.items():
            if any(keyword in problema_lower for keyword in keywords):
                tipos_detectados.append(tipo)
        
        if not tipos_detectados:
            tipos_detectados = ["general"]
            
        # Determine severity based on keywords and length
        severidad = self._determine_severity(problema_lower)
        
        return {
            "tipo": tipos_detectados,
            "severidad": severidad,
            "riesgo_alto": riesgo_alto
        }
    
    def _determine_severity(self, problema_lower: str) -> str:
        high_severity_keywords = [
            "crisis", "urgente", "grave", "severo", "crítico", "emergencia",
            "renunciar", "despedir", "abandonar", "colapso", "imposible"
        ]
        
        medium_severity_keywords = [
            "problema", "dificultad", "conflicto", "preocupación", "bajo",
            "disminución", "deterioro", "complicado"
        ]
        
        if any(keyword in problema_lower for keyword in high_severity_keywords):
            return "alta"
        elif any(keyword in problema_lower for keyword in medium_severity_keywords):
            return "media"
        else:
            return "baja"
    
    def generate_intake_questions(self, problema: str, rol: str) -> List[str]:
        """Generate adaptive intake questions when more information is needed"""
        questions = []
        problema_lower = problema.lower()
        
        # Role-specific questions
        if rol == "agente":
            questions.extend([
                "¿Puedes describir con más detalle qué situación específica estás experimentando?",
                "¿Cuándo comenzaste a notar este problema y con qué frecuencia ocurre?",
                "¿Qué has intentado hacer hasta ahora para manejar esta situación?"
            ])
        else:  # moderador
            questions.extend([
                "¿Qué comportamientos específicos has observado en el agente?",
                "¿Cuáles son las métricas actuales que te preocupan (AHT, CSAT, FCR, etc.)?",
                "¿Qué intervenciones previas se han realizado con este agente?"
            ])
        
        # Context-specific questions based on keywords
        if any(word in problema_lower for word in ["venta", "cierre", "meta"]):
            questions.append("¿Cuál es la tasa de cierre actual comparada con el objetivo?")
        
        if any(word in problema_lower for word in ["cliente", "queja", "reclamo"]):
            questions.append("¿Qué tipo de interacciones con clientes están generando más dificultades?")
            
        if any(word in problema_lower for word in ["estrés", "cansancio", "burnout"]):
            questions.append("¿Cómo está afectando esto el bienestar general y la vida personal?")
        
        # Return maximum 3 questions
        return questions[:3]
