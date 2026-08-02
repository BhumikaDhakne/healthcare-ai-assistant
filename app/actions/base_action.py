from abc import ABC, abstractmethod

from app.schemas.ai_response_schema import AutomationAction
from app.schemas.action_result_schema import ActionResult



class BaseAction(ABC):  # we have created this file as it works as a contract which helps every automated action to be exceuted using execute function
    @abstractmethod
    def execute(self, action: AutomationAction)-> ActionResult:
        pass