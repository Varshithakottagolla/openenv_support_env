from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

try:
    from openenv.core.env_server.types import Action, Observation
    HasCore = True
except ImportError:
    HasCore = False
    class Action(BaseModel): pass
    class Observation(BaseModel): pass

class SupportAction(Action):
    """
    Action that the agent takes on the support ticket.
    action_type can be:
    - 'route': routes the ticket to a specified department
    - 'reply': drafts a reply to the user
    """
    action_type: str = Field(..., description="Action type: 'route' or 'reply'")
    ticket_id: str = Field(..., description="ID of the ticket to act on")
    department: Optional[str] = Field(None, description="Department to route to. e.g. 'IT Support', 'Billing', 'Tier 3 Engineering'")
    message: Optional[str] = Field(None, description="The reply message to the user")
    tag: Optional[str] = Field(None, description="Any tag to apply, e.g. 'high-severity'")

class TicketNode(BaseModel):
    ticket_id: str
    subject: str
    body: str

class SupportObservation(Observation):
    """
    State representation returned to the Agent
    """
    success: bool = Field(True, description="Whether the last action succeeded")
    error_message: Optional[str] = Field(None, description="Error message if any")
    tickets: List[TicketNode] = Field(default_factory=list, description="Tickets pending action")
    done: bool = Field(False, description="Is the environment completed")
    reward: float = Field(0.0, description="Grader reward")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata about the environment")
