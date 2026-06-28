"""
Standalone runnable demo app.

In your real platform, you would NOT run this file -- instead you'd do,
inside your existing app's main FastAPI instance:

    from shadow_vendors.routers import shadow_vendors
    app.include_router(shadow_vendors.router, prefix="/shadow-vendors", tags=["shadow-vendors"])

This file exists so the module can be demoed/tested standalone with:
    uvicorn shadow_vendors.main:app --reload --port 8001
"""

from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from shadow_vendors.routers import shadow_vendors
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(
    title="Shadow Vendor Discovery",
    description="Identifies vendors employees communicate with that aren't on the approved vendor master list, and risk-assesses them.",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(shadow_vendors.router, prefix="/shadow-vendors", tags=["shadow-vendors"])

STATIC_DIR = Path(__file__).resolve().parent / "static"

# Serve the demo frontend at "/". html=True makes "/" resolve to index.html.
# Mounted last so it doesn't shadow the API routes registered above.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="frontend")