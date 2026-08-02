from pydantic import BaseModel
#we have created this so that we can get the action result in this format

class ActionResult(BaseModel):
    action: str
    status: str
    message: str