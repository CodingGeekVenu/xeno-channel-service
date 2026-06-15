# 📡 Xeno Mock Channel Service

An isolated, asynchronous microservice built to simulate the full lifecycle of communication delivery. It demonstrates distributed system design principles by decoupling the message dispatching from the CRM core.

## ✨ Core Features
* **Non-Blocking Processing:** Immediately returns a `202 Accepted` response to the CRM to prevent blocking the main application thread.
* **Lifecycle Simulation:** Artificially introduces network latency and probabilistic delivery outcomes (85% Delivered, 15% Failed, 40% Open Rate).
* **Exponential Backoff Retries:** Implements robust fault tolerance. If the CRM webhook endpoint is momentarily unreachable, this service automatically retries delivery with exponential backoff (1s, 2s, 4s...) before dropping the event.

## 🛠 Tech Stack
* **Framework:** FastAPI (Python 3)
* **Concurrency:** Python `asyncio` & `BackgroundTasks`

## 🚀 Quick Start

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the Server:**
   ```bash
   uvicorn main:app --reload --port 8001
   ```

## 🏗 System Design Context
This service was explicitly separated from the main CRM repository to demonstrate how to handle volume, ordering, and failures in a realistic webhook-driven architecture.
