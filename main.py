from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
import asyncio
import random
import requests
import logging
import time

app = FastAPI(title="Xeno Mock Channel Service")
logging.basicConfig(level=logging.INFO)

class SendRequest(BaseModel):
    communication_id: int
    customer_id: int
    message: str
    channel: str
    webhook_url: str

def fire_webhook_with_retry(url: str, payload: dict, max_retries: int = 3):
    """
    System Design Flex: Exponential backoff for webhook delivery.
    If the CRM is momentarily unreachable, we retry before dropping the event.
    """
    for attempt in range(max_retries):
        try:
            logging.info(f"Attempting webhook for comm_id {payload['communication_id']} (Attempt {attempt + 1})")
            response = requests.post(url, json=payload, timeout=5)
            response.raise_for_status()
            logging.info(f"Webhook successful for comm_id {payload['communication_id']}")
            return
        except requests.exceptions.RequestException as e:
            wait_time = 2 ** attempt  # Waits 1s, then 2s, then 4s...
            logging.warning(f"Webhook failed: {e}. Retrying in {wait_time}s...")
            time.sleep(wait_time)
            
    logging.error(f"Failed to deliver webhook for comm_id {payload['communication_id']} after {max_retries} attempts.")

async def simulate_delivery_lifecycle(request: SendRequest):
    """Simulates network latency and randomized delivery outcomes."""
    # 1. Simulate processing and network transit time (1 to 3 seconds)
    await asyncio.sleep(random.uniform(1.0, 3.0))
    
    # 2. Simulate Delivery Outcome (85% Delivered, 15% Failed)
    status = "Delivered" if random.random() < 0.85 else "Failed"
    
    fire_webhook_with_retry(
        url=request.webhook_url, 
        payload={"communication_id": request.communication_id, "status": status}
    )
    
    if status == "Failed":
        return  # Lifecycle ends here if delivery fails
        
    # 3. Simulate User Engagement (If delivered, do they open it?)
    await asyncio.sleep(random.uniform(2.0, 5.0))
    
    if random.random() < 0.40:  # 40% chance the user opens the message
        fire_webhook_with_retry(
            url=request.webhook_url, 
            payload={"communication_id": request.communication_id, "status": "Opened"}
        )

@app.post("/send", status_code=202)
async def send_message(request: SendRequest, background_tasks: BackgroundTasks):
    """
    Accepts the send request from the CRM. 
    Returns 202 Accepted immediately so the CRM isn't blocked.
    """
    background_tasks.add_task(simulate_delivery_lifecycle, request)
    return {"status": "accepted", "message": "Queued for delivery"}