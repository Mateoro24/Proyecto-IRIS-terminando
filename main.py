from fastapi import FastAPI, HTTPException, Request, Response, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel, validator, Field
from typing import Optional, List, Dict, Any
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime, date
import os
import json
import uuid
import uvicorn
from coach_agent import CoachAgent
from classifier import Classifier
from models import Base, Employee, CoachingCase, CoachingSession

app = FastAPI(title="PROYECTO IRIS", description="AI Coach for Call Centers")

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize AI components
coach = CoachAgent()
classifier = Classifier()

# Moderator credentials (in production, use proper authentication)
MODERATOR_CREDENTIALS = {
    "admin": "iris2024",
    "supervisor": "coach123",
    "AgenteIris": "Rewaw95-",
    "ProyectoIris": "Rewaw95-"  # Usuario adicional más fácil de recordar
}

class CoachRequest(BaseModel):
    rol: str
    problema: str
    metricas: Optional[Dict[str, float]] = None
    contexto: Optional[str] = None
    depth: Optional[str] = "intermedio"
    
    @validator('rol')
    def validate_rol(cls, v):
        if v not in ['agente', 'moderador']:
            raise ValueError('rol must be either "agente" or "moderador"')
        return v
    
    @validator('depth')
    def validate_depth(cls, v):
        if v not in ['simple', 'intermedio', 'profundo']:
            raise ValueError('depth must be "simple", "intermedio", or "profundo"')
        return v
    
    @validator('problema')
    def validate_problema(cls, v):
        if len(v.strip()) < 10:
            raise ValueError('problema must be at least 10 characters long')
        return v

class LoginRequest(BaseModel):
    usuario: str
    contraseña: str

class ChatRequest(BaseModel):
    message: str
    session_id: str
    rol: str
    metricas: Optional[Dict[str, float]] = None
    
    @validator('message')
    def validate_message(cls, v):
        if len(v.strip()) < 3:
            raise ValueError('message must be at least 3 characters long')
        return v
        
class ExportRequest(BaseModel):
    respuesta_formateada: str
    titulo: Optional[str] = "Plan de Coaching - PROYECTO IRIS"

# New models for moderator functionality
class EmployeeCreate(BaseModel):
    employee_id: str = Field(..., min_length=1, max_length=20)
    full_name: str = Field(..., min_length=2, max_length=100)
    email: Optional[str] = Field(None, max_length=100)
    department: str = Field(..., min_length=1, max_length=50)
    position: str = Field(..., min_length=1, max_length=50)
    supervisor: str = Field(..., min_length=2, max_length=100)
    hire_date: Optional[date] = None

class CoachingCaseCreate(BaseModel):
    employee_id: str = Field(..., min_length=1)
    case_type: str = Field(..., pattern="^(rendimiento|actitud|personales|cumplimiento|habilidades|general)$")
    priority: str = Field(..., pattern="^(baja|media|alta|crítica)$")
    problem_description: str = Field(..., min_length=10)
    initial_observations: Optional[str] = None
    previous_actions: Optional[str] = None
    
    # Métricas actuales y objetivos
    current_aht: Optional[float] = None
    target_aht: Optional[float] = None
    current_csat: Optional[float] = None
    target_csat: Optional[float] = None
    current_fcr: Optional[float] = None
    target_fcr: Optional[float] = None
    current_qa: Optional[float] = None
    target_qa: Optional[float] = None
    current_sales: Optional[float] = None
    target_sales: Optional[float] = None

class ModeratorChatRequest(BaseModel):
    case_id: int
    message: str = Field(..., min_length=3)
    session_id: str

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}

@app.post("/login")
async def login(request: LoginRequest):
    """Login endpoint for moderators"""
    if request.usuario in MODERATOR_CREDENTIALS and MODERATOR_CREDENTIALS[request.usuario] == request.contraseña:
        return {"success": True, "message": "Login exitoso"}
    else:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

@app.post("/chat")
async def chat_with_iris(request: ChatRequest):
    """Main chat endpoint for continuous conversation"""
    try:
        response = await coach.chat_response(
            message=request.message,
            session_id=request.session_id,
            rol=request.rol,
            metricas=request.metricas
        )
        
        # Classify the current message for UI feedback
        classification = classifier.classify_problem(request.message)
        
        return {
            "response": response,
            "clasificacion": classification,
            "riesgo_alto": classification.get("riesgo_alto", False),
            "session_id": request.session_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in chat: {str(e)}")

@app.post("/chat/clear")
async def clear_chat(session_id: str):
    """Clear chat history for a session"""
    try:
        coach.clear_conversation(session_id)
        return {"message": "Conversation cleared", "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing chat: {str(e)}")

# Moderator-specific endpoints
@app.post("/moderator/employees")
async def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    """Create a new employee record"""
    try:
        # Check if employee ID already exists
        existing = db.query(Employee).filter(Employee.employee_id == employee.employee_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Employee ID already exists")
        
        db_employee = Employee(
            employee_id=employee.employee_id,
            full_name=employee.full_name,
            email=employee.email,
            department=employee.department,
            position=employee.position,
            supervisor=employee.supervisor,
            hire_date=employee.hire_date
        )
        db.add(db_employee)
        db.commit()
        db.refresh(db_employee)
        
        return {"message": "Employee created successfully", "employee_id": db_employee.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating employee: {str(e)}")

@app.get("/moderator/employees")
async def get_employees(db: Session = Depends(get_db)):
    """Get all employees"""
    try:
        employees = db.query(Employee).all()
        return [{"id": emp.id, "employee_id": emp.employee_id, "full_name": emp.full_name, 
                "department": emp.department, "position": emp.position} for emp in employees]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching employees: {str(e)}")

@app.post("/moderator/cases")
async def create_coaching_case(case: CoachingCaseCreate, moderator_username: str, db: Session = Depends(get_db)):
    """Create a new coaching case"""
    try:
        # Find employee by employee_id
        employee = db.query(Employee).filter(Employee.employee_id == case.employee_id).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Employee not found")
        
        # Generate case number (shorter to fit VARCHAR(20))
        case_number = f"C{datetime.now().strftime('%m%d')}{str(uuid.uuid4())[:6].upper()}"
        
        # Check for high risk indicators
        classification = classifier.classify_problem(case.problem_description)
        
        db_case = CoachingCase(
            case_number=case_number,
            employee_id=employee.id,
            moderator_username=moderator_username,
            case_type=case.case_type,
            priority=case.priority,
            problem_description=case.problem_description,
            initial_observations=getattr(case, 'initial_observations', None),
            previous_actions=getattr(case, 'previous_actions', None),
            current_aht=case.current_aht,
            target_aht=case.target_aht,
            current_csat=case.current_csat,
            target_csat=case.target_csat,
            current_fcr=case.current_fcr,
            target_fcr=case.target_fcr,
            current_qa=case.current_qa,
            target_qa=case.target_qa,
            current_sales=case.current_sales,
            target_sales=case.target_sales,
            high_risk=classification.get("riesgo_alto", False)
        )
        db.add(db_case)
        db.commit()
        db.refresh(db_case)
        
        return {
            "message": "Coaching case created successfully", 
            "case_id": db_case.id,
            "case_number": db_case.case_number,
            "high_risk": db_case.high_risk
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating case: {str(e)}")

@app.get("/moderator/cases")
async def get_coaching_cases(db: Session = Depends(get_db)):
    """Get all coaching cases"""
    try:
        cases = db.query(CoachingCase).join(Employee).all()
        return [{
            "case_id": case.id,
            "case_number": case.case_number,
            "employee_name": case.employee.full_name,
            "case_type": case.case_type,
            "priority": case.priority,
            "status": case.status,
            "high_risk": case.high_risk,
            "created_at": case.created_at
        } for case in cases]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching cases: {str(e)}")

@app.post("/moderator/chat")
async def moderator_chat(request: ModeratorChatRequest, db: Session = Depends(get_db)):
    """Chat endpoint for moderators with case tracking"""
    try:
        # Get the coaching case
        case = db.query(CoachingCase).filter(CoachingCase.id == request.case_id).first()
        if not case:
            raise HTTPException(status_code=404, detail="Coaching case not found")
        
        # Build metrics context for AI
        metrics = {}
        if case.current_aht: metrics['aht'] = case.current_aht
        if case.current_csat: metrics['csat'] = case.current_csat
        if case.current_fcr: metrics['fcr'] = case.current_fcr
        if case.current_qa: metrics['qa'] = case.current_qa
        if case.current_sales: metrics['sales'] = case.current_sales
        
        # Get AI response
        response = await coach.chat_response(
            message=request.message,
            session_id=request.session_id,
            rol="moderador",
            metricas=metrics if metrics else None
        )
        
        # Classify the message
        classification = classifier.classify_problem(request.message)
        
        # Save coaching session to database
        session_record = CoachingSession(
            case_id=case.id,
            session_id=request.session_id,
            conversation_history=json.dumps([{"user": request.message, "ai": response}]),
            ai_response=response,
            classification=json.dumps(classification),
            messages_count=1
        )
        db.add(session_record)
        
        # Update case if high risk detected
        if classification.get("riesgo_alto", False):
            case.high_risk = True
            case.escalation_needed = True
        
        db.commit()
        
        return {
            "response": response,
            "classification": classification,
            "case_info": {
                "case_number": case.case_number,
                "employee_name": case.employee.full_name,
                "priority": case.priority,
                "high_risk": case.high_risk
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error in moderator chat: {str(e)}")

@app.post("/coach")
async def get_coaching_plan(request: CoachRequest):
    """Main coaching endpoint"""
    try:
        # Classify the problem
        classification = classifier.classify_problem(request.problema)
        
        # Check if we need more information
        if len(request.problema.strip()) < 30:
            preguntas = classifier.generate_intake_questions(request.problema, request.rol)
            return {
                "respuesta_formateada": None,
                "clasificacion": classification,
                "preguntas_clave": preguntas,
                "riesgo_alto": classification.get("riesgo_alto", False),
                "kpis_sugeridos": ["AHT", "CSAT", "FCR", "tasa_cierre", "QA"],
                "depth_efectivo": request.depth
            }
        
        # Generate coaching response
        respuesta = await coach.generate_coaching_response(
            problema=request.problema,
            rol=request.rol,
            metricas=request.metricas,
            contexto=request.contexto,
            depth=request.depth or "intermedio"
        )
        
        return {
            "respuesta_formateada": respuesta,
            "clasificacion": classification,
            "preguntas_clave": None,
            "riesgo_alto": classification.get("riesgo_alto", False),
            "kpis_sugeridos": ["AHT", "CSAT", "FCR", "tasa_cierre", "QA"],
            "depth_efectivo": request.depth
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating coaching plan: {str(e)}")

@app.post("/export-md")
async def export_markdown(request: ExportRequest):
    """Export coaching plan as markdown file"""
    try:
        # Create markdown content
        markdown_content = f"# {request.titulo}\n\n"
        markdown_content += f"Generado por PROYECTO IRIS - Coach de IA para Call Centers\n\n"
        markdown_content += "---\n\n"
        markdown_content += request.respuesta_formateada
        
        # Create a temporary file response
        filename = "plan_coaching_iris.md"
        
        response = Response(
            content=markdown_content,
            media_type="text/markdown",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting markdown: {str(e)}")

@app.get("/quote")
async def get_daily_quote():
    """Get motivational quote of the day"""
    quotes = [
        {
            "text": "El éxito no es final, el fracaso no es fatal: es el coraje de continuar lo que cuenta.",
            "author": "Winston Churchill"
        },
        {
            "text": "La calidad nunca es un accidente; siempre es el resultado de un esfuerzo inteligente.",
            "author": "John Ruskin"
        },
        {
            "text": "El servicio al cliente no es un departamento, es una actitud.",
            "author": "Anónimo"
        },
        {
            "text": "Tu actitud, no tu aptitud, determinará tu altitud.",
            "author": "Zig Ziglar"
        },
        {
            "text": "La excelencia es un arte ganado por entrenamiento y habituación.",
            "author": "Aristóteles"
        }
    ]
    
    import random
    quote = random.choice(quotes)
    return quote

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main application"""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Application not found</h1>", status_code=404)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)
