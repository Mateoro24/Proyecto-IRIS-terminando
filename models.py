from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import json

Base = declarative_base()

class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String(20), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=True)
    department = Column(String(50), nullable=False)
    position = Column(String(50), nullable=False)
    supervisor = Column(String(100), nullable=False)
    hire_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relación con casos de coaching
    coaching_cases = relationship("CoachingCase", back_populates="employee")

class CoachingCase(Base):
    __tablename__ = "coaching_cases"
    
    id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(30), unique=True, index=True, nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    moderator_username = Column(String(50), nullable=False)
    
    # Información del caso
    case_type = Column(String(30), nullable=False)  # rendimiento, actitud, personales, etc.
    priority = Column(String(10), nullable=False)   # baja, media, alta, crítica
    status = Column(String(20), nullable=False, default="active")  # active, resolved, escalated
    
    # Métricas de rendimiento
    current_aht = Column(Float, nullable=True)
    target_aht = Column(Float, nullable=True)
    current_csat = Column(Float, nullable=True)
    target_csat = Column(Float, nullable=True)
    current_fcr = Column(Float, nullable=True)
    target_fcr = Column(Float, nullable=True)
    current_qa = Column(Float, nullable=True)
    target_qa = Column(Float, nullable=True)
    current_sales = Column(Float, nullable=True)
    target_sales = Column(Float, nullable=True)
    
    # Contexto y observaciones
    problem_description = Column(Text, nullable=False)
    initial_observations = Column(Text, nullable=True)
    previous_actions = Column(Text, nullable=True)
    
    # Flags de riesgo
    high_risk = Column(Boolean, default=False)
    escalation_needed = Column(Boolean, default=False)
    follow_up_required = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relaciones
    employee = relationship("Employee", back_populates="coaching_cases")
    coaching_sessions = relationship("CoachingSession", back_populates="case")

class CoachingSession(Base):
    __tablename__ = "coaching_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("coaching_cases.id"), nullable=False)
    session_id = Column(String(50), nullable=False)  # UUID de la sesión de chat
    
    # Contenido de la sesión
    conversation_history = Column(Text, nullable=False)  # JSON con historial completo
    ai_response = Column(Text, nullable=False)
    classification = Column(Text, nullable=True)  # JSON con clasificación del problema
    
    # Métricas de la sesión
    session_duration = Column(Integer, nullable=True)  # en minutos
    messages_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relación
    case = relationship("CoachingCase", back_populates="coaching_sessions")