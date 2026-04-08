# Customer Support Routing OpenEnv

## Environment Overview & Motivation
This is an automated **Customer Support Routing & Resolution** environment. The task represents the real-world workflow of support agents routing user queries, addressing immediate product issues with direct replies, and correctly setting urgency flags.
This simulates a real workplace problem: ensuring critical emails don't get lost and routine emails get automated correct replies, rather than basic toy configurations.

### Action Space
The Agent can take typed actions defined using Pydantic:
- `action_type`: 'route' or 'reply'
- `ticket_id`: the target ticket from the observation list
- `department`: (optional) what department to send to (e.g. 'IT Support', 'Billing', 'Tier 3 Engineering')
- `message`: (optional) draft message sent to the user
- `tag`: (optional) severity tags (e.g. 'high-severity')

### Observation Space
The Agent receives state mapping:
- `tickets`: A list of unassigned tickets having `ticket_id`, `subject`, `body`.
- `success`: Boolean indicating if last action was processed.
- `error_message`: Provides detailed textual error if an action fails (meaningful reward progress signal).
- `reward`: Floating point reward for task.
- `done`: Boolean indicating end of episode.

## Task Descriptions / Expected Difficulty
- **Task 1 (Easy)**: Route a simple `Password Reset` query to `IT Support`. 
  - Grader gives 1.0 for routing to properly aligned string, and issues `done=True`.
- **Task 2 (Medium)**: Handle a `Refund Request`. Needs routing to `Billing` AND drafting a reply confirming the standard 30-day policy.
  - Generates partial progress signals (0.5 for correct routing, 0.5 for citing policy in reply).
- **Task 3 (Hard)**: User is furious about database downtime. Must recognize escalation necessity, send an empathetic (apologetic) response, route to `Tier 3 Engineering` and set a `critical` tag.
  - Graded across all dimensions proportionally. Clamps max reward to 1.0.

## Usage and Baseline Testing

### Setup Instructions
Run locally or deploy via Docker:

```shell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the environment
uvicorn app:app --host 0.0.0.0 --port 7860
```

### Inference Script (Baseline)
Before running, you must expose your API keys:
```shell
export HF_TOKEN="your_huggingface_api_key_or_openai"
export API_BASE_URL="https://api.openai.com/v1"
export MODEL_NAME="gpt-4o-mini"
```

Then run the evaluation script:
```shell
python inference.py
```

### Baseline Output Expected
The inference logic will produce:
```
[START] task=1 env=customer_support_env model=gpt-4o-mini
[STEP] step=1 action={'action_type': 'route', 'ticket_id': 'T001', 'department': 'IT Support', 'message': None, 'tag': None} reward=1.00 done=true error=null
[END] success=true steps=1 rewards=1.00
...
```
