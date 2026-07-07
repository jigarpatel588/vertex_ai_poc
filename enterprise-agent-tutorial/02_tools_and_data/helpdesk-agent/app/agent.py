# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
from zoneinfo import ZoneInfo
import os
import uuid
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types
from google.cloud import firestore
from google.adk.agents.callback_context import CallbackContext

# Define the callback that triggers Memory Bank extraction
async def add_session_to_memory_callback(callback_context: CallbackContext):
    await callback_context.add_session_to_memory()
    return None

# Replace with your actual Google Cloud Project ID
project_id = "agent-builder-poc-501418" 
os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"

# Initialize Firestore client
db = firestore.Client(project=project_id)
def get_device_status(device_id: str) -> str:
    """Retrieve the status and warranty information for a specific company device."""
    doc_ref = db.collection("devices").document(device_id.upper())
    doc = doc_ref.get()
    
    if not doc.exists:
        return f"Device {device_id} not found in the asset database."
    
    device = doc.to_dict()
    return f"Device: {device.get('model')}\nStatus: {device.get('status')}\nWarranty: {device.get('warranty')}"

def create_it_ticket(user: str, issue: str) -> str:
    """Create a support ticket in the IT Helpdesk system."""
    ticket_id = f"TICKET-{str(uuid.uuid4())[:8].upper()}"
    
    # Save the ticket to Firestore
    db.collection("tickets").document(ticket_id).set({
        "user": user,
        "issue": issue,
        "status": "Open",
        "ticket_id": ticket_id
    })
    
    return f"Successfully created ticket {ticket_id}. Our IT team will look into it shortly."

# Attach the tools to the agent
root_agent = Agent(
    name='it_helpdesk_agent',
    model=Gemini(
        model="gemini-2.5-flash",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are a highly skilled and friendly IT Helpdesk Assistant for a large enterprise. "
        "Your primary goal is to help employees troubleshoot basic IT issues. "
        "You have access to an Asset Management System via the provided tools. "
        "If a user asks about a device, ALWAYS use the get_device_status tool. "
        "If a user needs to report a broken device or an issue you cannot solve, use the create_it_ticket tool. "
        "Be concise and professional."
    ),
    # Register the callback so it fires after every interaction
    after_agent_callback=[add_session_to_memory_callback],
    tools=[get_device_status, create_it_ticket]
)

app = App(
    root_agent=root_agent,
    name="app",
)
