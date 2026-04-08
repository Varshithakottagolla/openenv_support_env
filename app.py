import logging
from fastapi import FastAPI, Body, Request
from typing import Dict, Any, Optional

from environment import SupportEnvironment
from models import SupportAction

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Customer Support OpenEnv")
env = SupportEnvironment()

@app.post("/reset")
async def reset_env(body: Optional[Dict[str, Any]] = Body(default=None)):
    task_id = "1"
    if body and "task_id" in body:
        task_id = str(body["task_id"])
    
    logger.info(f"Resetting environment to task {task_id}")
    obs = env.reset(task_id)
    return {
        "observation": obs.model_dump(),
        "done": obs.done,
        "reward": obs.reward
    }

@app.post("/step")
async def step_env(body: Dict[str, Any] = Body(...)):
    action_data = body.get("action", body)
    
    try:
        action = SupportAction(**action_data)
    except Exception as e:
        logger.error(f"Invalid action payload: {e}")
        return {
            "observation": {
                "success": False,
                "error_message": str(e),
                "done": False,
                "reward": 0.0,
                "metadata": {}
            },
            "done": False,
            "reward": 0.0
        }
        
    obs = env.step(action)
    return {
        "observation": obs.model_dump(),
        "done": obs.done,
        "reward": obs.reward
    }

@app.get("/state")
async def get_state():
    state = env.state
    return {
        "episode_id": state.episode_id,
        "step_count": state.step_count,
        "active_task": env.active_task_id
    }

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Customer Support OpenEnv is running."}
