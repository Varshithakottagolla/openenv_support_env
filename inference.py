import os
import json
import logging
from openai import OpenAI

# Required environment variables
API_BASE_URL = os.getenv("API_BASE_URL", "https://api.openai.com/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
HF_TOKEN = os.getenv("HF_TOKEN")

if HF_TOKEN is None:
    raise ValueError("HF_TOKEN environment variable is required")

client = OpenAI(
    base_url=API_BASE_URL,
    api_key=HF_TOKEN
)

logging.basicConfig(level=logging.ERROR)

def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0
    )
    return response.choices[0].message.content

def run_task(task_id: str, env_url: str):
    import requests
    
    # Prompt formulation
    system_prompt = f"""You are a customer support agent.
You have the following actions available:
- `{{"action_type": "route", "ticket_id": "<id>", "department": "<dept>"}}`
- `{{"action_type": "reply", "ticket_id": "<id>", "message": "<msg>", "tag": "<tag>"}}`

Reply ONLY with valid JSON exactly matching the action you want to take.
"""

    # Print START standard line
    print(f"[START] task={task_id} env=customer_support_env model={MODEL_NAME}")
    
    rewards = []
    
    # Reset env
    res = requests.post(f"{env_url}/reset", json={"task_id": task_id})
    obs_data = res.json()
    done = obs_data.get("done", False)
    
    step = 0
    success = False
    
    while not done and step < 5:
        step += 1
        obs = obs_data.get("observation", {})
        tickets = obs.get("tickets", [])
        
        prompt = system_prompt + f"\n\nCurrent Tickets:\n{json.dumps(tickets)}\n\nWhat action do you take? Emit JSON dict."
        llm_reply = call_llm(prompt)
        
        # parse json
        action = None
        try:
            start_idx = llm_reply.find('{')
            end_idx = llm_reply.rfind('}')
            if start_idx != -1 and end_idx != -1:
                action = json.loads(llm_reply[start_idx:end_idx+1])
            else:
                action = {"action_type": "invalid", "ticket_id": "N/A"}
        except:
            action = {"action_type": "invalid", "ticket_id": "N/A"}
            
        # Step env
        step_res = requests.post(f"{env_url}/step", json={"action": action})
        obs_data = step_res.json()
        reward = float(obs_data.get("reward", 0.0))
        done = obs_data.get("done", False)
        error_msg = obs_data.get("observation", {}).get("error_message")
        
        rewards.append(reward)
        action_str = json.dumps(action).replace('"', "'").replace('\n', '')
        error_str = error_msg if error_msg else "null"
        
        print(f"[STEP] step={step} action={action_str} reward={reward:.2f} done={str(done).lower()} error={error_str}")
        
        if done:
            success = (reward > 0.0)
            break
            
    rewards_str = ",".join([f"{r:.2f}" for r in rewards])
    print(f"[END] success={str(success).lower()} steps={step} rewards={rewards_str}")

if __name__ == "__main__":
    env_url = os.getenv("ENV_URL", "http://127.0.0.1:7860")
    for task in ["1", "2", "3"]:
        run_task(task, env_url)
