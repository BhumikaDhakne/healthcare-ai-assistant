from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models.event import OperationalEvent
from app.schemas.event_schema import EventRequest
from app.schemas.operational_event_schema import PersistedOperationalEvent
from app.services.ai_service import AIService
from app.exceptions import AIServiceError, EventPersistenceError
from app.actions.action_engine import ActionEngine
from app.services.event_persistence_service import EventPersistenceService


app = FastAPI(
    title="Healthcare Operations AI Assistant",
    description="First API for receiving healthcare operational events.",
    version="1.0"
)


# ============================================================
# CORS CONFIGURATION
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# SERVICES
# ============================================================

ai_service = AIService()
action_engine = ActionEngine()
event_persistence_service = EventPersistenceService()


# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():
    return {
        "message": "Your Healthcare Operations AI Assistant is running!"
    }


# ============================================================
# CREATE OPERATIONAL EVENT
# ============================================================

@app.post("/operational-events")
def create_event(event: EventRequest):

    # Create an OperationalEvent object
    operational_event = OperationalEvent(
        event_id=event.event_id,
        member_id=event.member_id,
        department=event.department,
        issue=event.issue,
        event_description=event.event_description
    )

    try:

        # Send event to AI Service
        ai_response = ai_service.analyze_event(
            operational_event
        )

        # Execute automation actions
        action_results = action_engine.execute_actions(
            operational_event.event_id,
            ai_response
        )

        event_persistence_service.persist_processed_event(
            event,
            ai_response,
            action_results,
        )

        return {
            "ai_response": ai_response,
            "action_results": action_results
        }

    except AIServiceError:

        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable."
        )

    except EventPersistenceError:

        raise HTTPException(
            status_code=500,
            detail="Operational event could not be saved."
        )


@app.get("/operational-events", response_model=list[PersistedOperationalEvent])
def list_events():
    try:
        return event_persistence_service.get_all_events()
    except EventPersistenceError:
        raise HTTPException(
            status_code=500,
            detail="Operational events could not be retrieved."
        )


   # Return the event as JSON and we have commented this as we don't need it anymore // just kept it for knowledhe purpose
    '''return {
        "message": "Event received successfully",
        "event": {
            "event_id": operational_event.event_id,
            "member_id": operational_event.member_id,
            "department": operational_event.department,
            "issue": operational_event.issue,
            "event_description": operational_event.event_description,
            "priority": operational_event.priority,
            "status": operational_event.status
        }
    }
  '''
