import os
from google.cloud import firestore

# Replace with your actual Google Cloud Project ID
project_id = "agent-builder-poc-501418" 
db = firestore.Client(project=project_id)

# Create the device document
db.collection("devices").document("LAPTOP-002").set({
    "model": "ThinkPad T14",
    "status": "Needs Repair",
    "warranty": "Expired"
})
print("Successfully seeded LAPTOP-002 into Firestore!")