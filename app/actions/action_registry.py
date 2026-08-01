from app.actions.ticket_action import TicketAction
from app.actions.notification_action import NotificationAction
from app.actions.incident_action import IncidentAction
# we imported all automated action classes here and added them in action registry that's it instead of writing if-else
ACTION_REGISTRY = {
    "CREATE_TICKET": TicketAction(),
    "NOTIFY_OWNER_TEAM": NotificationAction(),
    "CREATE_INCIDENT" : IncidentAction()
}