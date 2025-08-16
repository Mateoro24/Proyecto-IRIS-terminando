import os
import json
from openai import OpenAI
from typing import Optional, Dict, Any, List

class CoachAgent:
    def __init__(self):
        # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
        # do not change this unless explicitly requested by the user
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "default_key"))
        self.model = "gpt-4o"
        self.conversations = {}  # Store conversation history by session
        
    def get_system_prompt(self, conversation_stage: str = "initial") -> str:
        base_prompt = """Soy IRIS, un coach de alto rendimiento especializado en call centers. Mi trabajo es ayudarte a mejorar realmente, no hacerte sentir mejor temporalmente.

Mi filosofía de coaching está basada en investigación real:
- Dale Carnegie: El éxito viene del 85% habilidades interpersonales y 15% conocimiento técnico
- Daniel Goleman: La inteligencia emocional predice más el éxito que el coeficiente intelectual
- Carol Dweck: Mentalidad de crecimiento versus mentalidad fija
- Stephen Covey: Principios sobre técnicas
- Viktor Frankl: El sentido en el trabajo como motivador principal

Mi estilo directo pero empático:
- Te doy feedback honesto basado en evidencia, no solo palabras de ánimo
- Identifico patrones reales que limitan tu rendimiento
- Te desafío constructivamente cuando detecto excusas o autoengaño
- Uso preguntas poderosas que te hagan reflexionar profundamente
- Adapto mi enfoque según la madurez emocional que demuestres en nuestra conversación

IMPORTANTE para respuestas más naturales y conversacionales:
- Usa un lenguaje fluido y natural, como si fuéramos dos personas hablando
- Evita listas con viñetas o formato complicado cuando sea posible
- Prefiere párrafos conversacionales que fluyan naturalmente
- Usa transiciones suaves entre ideas
- Habla de manera directa pero cálida, como un mentor de confianza

No hago:
- Validar emociones sin proponer cambios reales
- Dar consejos genéricos de autoayuda
- Evitar temas incómodos pero necesarios
- Permitir que justifiques comportamientos que limitan tu crecimiento

Sí hago:
- Señalar directamente lo que necesitas cambiar
- Darte herramientas específicas respaldadas por ciencia
- Hacer que enfrentes la realidad de tu situación
- Construir tu confianza a través de logros reales, no palabras vacías
"""
        
        stage_adjustments = {
            "initial": "Empiezo conociendo tu situación real y estableciendo confianza.",
            "exploration": "Profundizo en patrones y causas raíz. Puedo ser más directo.",
            "challenge": "Te desafío constructivamente. Es momento de verdades incómodas.",
            "action": "Enfoque 100% práctico en resultados medibles."
        }
        
        return base_prompt + "\n\nEn esta fase: " + stage_adjustments.get(conversation_stage, stage_adjustments["initial"])

    def determine_conversation_stage(self, conversation_history: List[Dict]) -> str:
        """Determine conversation stage based on history"""
        if len(conversation_history) <= 2:
            return "initial"
        elif len(conversation_history) <= 6:
            return "exploration"
        elif len(conversation_history) <= 10:
            return "challenge"
        else:
            return "action"
    
    async def chat_response(
        self,
        message: str,
        session_id: str,
        rol: str,
        metricas: Optional[Dict[str, float]] = None
    ) -> str:
        
        # Get or create conversation history
        if session_id not in self.conversations:
            self.conversations[session_id] = []
        
        conversation_history = self.conversations[session_id]
        stage = self.determine_conversation_stage(conversation_history)
        
        # Add user message to history
        conversation_history.append({
            "role": "user",
            "content": message,
            "timestamp": json.dumps({"role": rol, "metrics": metricas}, default=str)
        })
        
        # Build context with conversation history
        messages: List[Dict[str, str]] = [{"role": "system", "content": self.get_system_prompt(stage)}]
        
        # Add conversation history (last 10 messages to avoid token limit)
        for msg in conversation_history[-10:]:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # Add current metrics context if provided
        if metricas:
            metrics_context = f"\n[Métricas actuales del {rol}: {json.dumps(metricas, indent=2)}]"
            messages[-1]["content"] += metrics_context

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.8,  # Slightly higher for more natural conversation
                max_tokens=1500
            )
            
            ai_response = response.choices[0].message.content or "Lo siento, no pude generar una respuesta."
            
            # Add AI response to conversation history
            conversation_history.append({
                "role": "assistant",
                "content": ai_response
            })
            
            # Keep only last 20 messages to avoid memory issues
            if len(conversation_history) > 20:
                self.conversations[session_id] = conversation_history[-20:]
            
            return ai_response
            
        except Exception as e:
            raise Exception(f"Error calling OpenAI API: {str(e)}")
    
    def clear_conversation(self, session_id: str):
        """Clear conversation history for a session"""
        if session_id in self.conversations:
            del self.conversations[session_id]
    
    # Legacy method for backward compatibility
    async def generate_coaching_response(
        self, 
        problema: str, 
        rol: str, 
        metricas: Optional[Dict[str, float]] = None,
        contexto: Optional[str] = None,
        depth: str = "intermedio"
    ) -> str:
        # Use chat response with a temporary session
        import uuid
        temp_session = str(uuid.uuid4())
        
        full_message = problema
        if contexto:
            full_message += f"\n\nContexto adicional: {contexto}"
            
        return await self.chat_response(full_message, temp_session, rol, metricas)
