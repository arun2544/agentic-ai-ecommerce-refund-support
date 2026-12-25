"""Settings, data and the per-request ledger shared by all packages."""
import json
import os
from datetime import date
from pathlib import Path 

from dotenv import load_dotenv

load_dotenv()   # keys first: Langfuse reads them when it starts
os.environ.setdefault("LANGFUSE_TRACING_ENVIRONMENT", "development")   # evals.py sets "evaluation"

ROOT = Path(__file__).parent
ORDERS = json.loads((ROOT / "data" / "orders.json").read_text(encoding="utf-8"))
TODAY, CUSTOMER = date(2026, 10, 16), "C100"      # fixed date so every run is reproducible

# What the tools actually did in this conversation. Evals and the UI read this, not the reply.
ledger = {"refunds": [], "escalations": [], "faults": {}, "get_order_calls": 0, "guarded": True, "clear_errors": True}
