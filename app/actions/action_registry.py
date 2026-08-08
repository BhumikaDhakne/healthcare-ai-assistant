from app.actions.business.ticket_action import TicketAction
from app.actions.communication.notification_action import NotificationAction
from app.actions.business.incident_action import IncidentAction
from app.actions.communication.email_action import EmailAction
from app.actions.business.escalation_action import EscalateAction
# we imported all automated action classes here and added them in action registry that's it instead of writing if-else
ACTION_REGISTRY = {
    "CREATE_TICKET": TicketAction(),
    "NOTIFY_OWNER_TEAM": NotificationAction(),
    "CREATE_INCIDENT" : IncidentAction(),
    "SEND_EMAIL": EmailAction(),
    "ESCALATE_CASE" : EscalateAction()
}