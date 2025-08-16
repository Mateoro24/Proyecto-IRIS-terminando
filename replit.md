# Overview

PROYECTO IRIS is an AI-powered coaching application specifically designed for call center environments. It provides intelligent, personalized coaching for agents and moderators using advanced AI to generate structured action plans, immediate interventions, and long-term improvement strategies. The application features dual authentication modes (anonymous agent access for privacy and credential-based moderator access), voice capabilities, and comprehensive call center metrics integration.

# User Preferences

Preferred communication style: Simple, everyday language.
Voice synthesis improvements: More natural, human-like speech without robotic formatting characters.
Interface requirements: Technical interface for moderators with detailed metrics validation and appropriate field ranges for call center KPIs.
Data validation: Specific ranges and real-time validation for performance metrics (AHT, CSAT, FCR, QA, Sales).

# System Architecture

## Frontend Architecture
- **Technology Stack**: Static HTML/CSS/JavaScript with Tailwind CSS for styling
- **Design System**: Dark mode by default with theme toggle, responsive design using Montserrat + Open Sans fonts
- **Voice Integration**: Web Speech API for text-to-speech and speech-to-text capabilities
- **Authentication Flow**: Dual-path design with immediate agent access (anonymous) and credential-based moderator access
- **User Interface**: Single-page application with wizard-style coaching interface and professional unDraw illustrations

## Backend Architecture
- **Framework**: FastAPI (Python) serving both API endpoints and static frontend files
- **Database**: PostgreSQL with SQLAlchemy ORM for employee and coaching case management
- **Data Models**: Employee, CoachingCase, and CoachingSession tables with comprehensive tracking
- **AI Integration**: OpenAI GPT-4o model for coaching responses through dedicated CoachAgent class
- **Classification System**: Custom Classifier for problem categorization, severity assessment, and high-risk detection
- **Response Structure**: Mandatory 5-section markdown format (Diagnosis, Immediate Action, Improvement Plan, Applied Scripts, Follow-up)
- **Metrics Validation**: Real-time validation with industry-standard ranges for call center KPIs

## Core Components
- **CoachAgent**: Handles AI coaching logic with specialized call center prompts and formatting
- **Classifier**: Analyzes problems for type, severity, and risk level using keyword-based classification
- **Authentication**: Simple credential verification for moderator access with dual-flow design
- **Voice System**: Browser-based speech synthesis and recognition for accessibility
- **Database Models**: Employee and CoachingCase entities with full relationship mapping
- **Moderator Interface**: Technical registration form with metrics validation and case management
- **Metrics Validation**: Real-time field validation with appropriate ranges for each call center KPI

## Data Flow
### Agent Flow (Anonymous)
- Direct access to chat interface without registration
- Basic coaching responses with optional metrics input
- No data persistence for privacy

### Moderator Flow (Technical)
- Credential-based authentication
- Employee registration with comprehensive data collection
- Case creation with detailed metrics (AHT: 1-30min, CSAT: 0-100%, FCR: 0-100%, QA: 0-100%, Sales: 0-1000)
- Real-time validation with industry-standard ranges
- Database persistence for tracking and analytics
- Specialized coaching responses with case context
- Backend processes requests through classification and AI coaching pipeline
- Structured responses returned in markdown format with metadata (risk flags, KPIs, classifications)
- Export functionality for markdown file downloads

## Security & Privacy
- Anonymous agent access to protect privacy
- No PII storage for agent sessions
- Environment variable configuration for API keys
- High-risk situation detection with escalation recommendations

# External Dependencies

## AI Services
- **OpenAI API**: GPT-4o model for generating coaching responses and action plans
- **Configuration**: Requires OPENAI_API_KEY environment variable

## Frontend Libraries
- **Tailwind CSS**: Utility-first CSS framework via CDN
- **Google Fonts**: Montserrat and Open Sans font families
- **Font Awesome**: Icon library for UI elements
- **Web Speech API**: Browser-native speech synthesis and recognition

## Backend Dependencies
- **FastAPI**: Modern Python web framework for API development
- **PostgreSQL**: Relational database for data persistence
- **SQLAlchemy**: ORM for database operations and model management
- **Alembic**: Database migration tool (if needed for schema changes)
- **Psycopg2**: PostgreSQL adapter for Python
- **OpenAI Python Client**: Official OpenAI API client library
- **Pydantic**: Data validation and serialization with v2 compatibility
- **Uvicorn**: ASGI server for FastAPI deployment

## Deployment Requirements
- Python 3.8+ runtime environment
- Environment variable support for configuration
- Static file serving capability for frontend assets
- HTTPS recommended for Web Speech API functionality in production