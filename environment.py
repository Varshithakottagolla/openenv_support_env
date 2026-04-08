import logging
from uuid import uuid4
from typing import List, Dict
from models import SupportAction, SupportObservation, TicketNode

# For mocking state OpenEnv type
class State:
    def __init__(self, episode_id: str, step_count: int):
        self.episode_id = episode_id
        self.step_count = step_count

class SupportEnvironment:
    def __init__(self):
        self._state = State(episode_id=str(uuid4()), step_count=0)
        self.active_task_id = "1"
        self.tickets: List[TicketNode] = []
        self.cumulative_reward = 0.0
        self.done = False

    def load_task(self, task_id: str):
        """Loads a specific task."""
        self.active_task_id = str(task_id)
        self.cumulative_reward = 0.0
        self.done = False
        self._state.step_count = 0
        self._state.episode_id = str(uuid4())

        if self.active_task_id == "1":
            # Task 1 (Easy): Route simple ticket
            self.tickets = [
                TicketNode(ticket_id="T001", subject="Password Reset", body="Hi, I need help resetting my employee portal password.")
            ]
        elif self.active_task_id == "2":
            # Task 2 (Medium): Refund routing and replying
            self.tickets = [
                TicketNode(ticket_id="T002", subject="Refund Request", body="I was charged twice this month. Please issue a refund according to your 30-day policy.")
            ]
        elif self.active_task_id == "3":
            # Task 3 (Hard): De-escalate and route
            self.tickets = [
                TicketNode(ticket_id="T003", subject="URGENT: SYSTEM DOWN", body="Our production database crashed after the latest update. Fix it now!!")
            ]
        else:
            self.tickets = []
            self.done = True

    def reset(self, task_id: str = "1") -> SupportObservation:
        self.load_task(task_id)
        return SupportObservation(
            success=True,
            tickets=self.tickets,
            done=self.done,
            reward=0.0,
            metadata={"message": f"Environment reset to task {self.active_task_id}", "task_id": self.active_task_id}
        )

    def step(self, action: SupportAction) -> SupportObservation:
        self._state.step_count += 1
        reward = 0.0
        error_msg = None
        success = True

        target_ticket = next((t for t in self.tickets if t.ticket_id == action.ticket_id), None)
        if not target_ticket:
            return SupportObservation(
                success=False,
                error_message=f"Ticket {action.ticket_id} not found.",
                tickets=self.tickets,
                done=self.done,
                reward=0.0
            )

        if self.active_task_id == "1":
            if action.action_type == "route":
                department = (action.department or "").lower()
                if "it" in department or "support" in department:
                    reward = 1.0
                    self.done = True
                else:
                    error_msg = f"Wrong department '{department}'. Password reset goes to IT Support."
                    reward = 0.0
                    self.done = True
            else:
                error_msg = "Task 1 requires routing, not just replying."

        elif self.active_task_id == "2":
            if action.action_type == "route":
                if "billing" in (action.department or "").lower():
                    reward += 0.5
                else:
                    error_msg = "Refunds go to billing."
                    self.done = True
            if action.action_type == "reply":
                msg = (action.message or "").lower()
                if "policy" in msg or "30-day" in msg or "refund" in msg:
                    reward += 0.5
                    self.done = True
                else:
                    error_msg = "Reply did not cite refund policy correctly."

            if self._state.step_count >= 2:
                self.done = True

        elif self.active_task_id == "3":
            if action.action_type == "route":
                dep = (action.department or "").lower()
                if "tier 3" in dep or "engineering" in dep:
                    reward += 0.3
            if action.action_type == "reply":
                msg = (action.message or "").lower()
                if "apolog" in msg or "sorry" in msg or "understand" in msg:
                    reward += 0.4
            if action.tag:
                tag = action.tag.lower()
                if "high" in tag or "critical" in tag or "severity" in tag:
                    reward += 0.3
            
            if self._state.step_count >= 3 or ("apolog" in str(action.message).lower() and "tier 3" in str(action.department).lower()):
                self.done = True

        # Clamp reward to max 1.0
        self.cumulative_reward = min(1.0, self.cumulative_reward + reward)

        if self.done:
            self.tickets = []

        return SupportObservation(
            success=success,
            error_message=error_msg,
            tickets=self.tickets,
            done=self.done,
            reward=self.cumulative_reward,
            metadata={"step": self._state.step_count, "task_id": self.active_task_id}
        )

    @property
    def state(self):
        return self._state
