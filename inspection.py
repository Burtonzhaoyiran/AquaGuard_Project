import os
from google import genai
from google.genai import types
import json

def inspect_dispenser(photo_bytes, mime_type):
    client=genai.Client(
        api_key=os.environ['GEMINI_API_KEY']
    )

    prompt="""
    First, determine whether a water dispenser is clearly visible.
    
    If no water dispenser is visible, return Pending.
    
    If a water dispenser is visible, inspect:
    1. Visible stains and dirt
    2. Mineral deposits or residue
    3. Obvious physical damage
    
    Classify the dispenser as:
    
    Green: No obvious visible issues.
    Yellow: Minor visible stains, residue, or damage.
    Red: Significany visible staind, residue, or damage.
    Pending: No dispenser is visible, or the image is insufficient
    
    Provide:
    
    Status: Green / Yellow / Red / Pending
    
    Reason: A short explanation of your observations.
    
    Do not make claims about water quality or bacterial safety.
    
    Return your result as a valid JSON object.
    
    Use exactly these two keys:
    "status"
    "reason"
    
    the status must be one of:
    Green, Yellow, Red, Pending.
    
    Example:
    {
        "status": "Yellow",
        "reason": "Minor visible stains near the nozzle."
    }
    
    Do not include any text outside the JSON object
    """

    response=client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[
            prompt,
            types.Part.from_bytes(
                data=photo_bytes,
                mime_type=mime_type
            )
        ]
    )

    return json.loads(response.text)
