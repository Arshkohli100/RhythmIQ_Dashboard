import re

def resolve_patient_context(filename: str):
    """
    Parses the uploaded filename to extract Patient Identifiers (PID).
    Used to link uploaded media with existing Electronic Health Records (EHR).
    """
    try:
        # Regex to find the first sequence of digits in the filename
        # e.g., "scan_patient_23.jpg" -> returns 23
        match = re.search(r'(\d+)', filename)
        
        if match:
            # Extract the ID and return it as an integer
            patient_id = int(match.group(1))
            
            # Map valid IDs to our reference cases (1 to 23)
            # If the ID found is within range [1, 23], use it.
            if 1 <= patient_id <= 23:
                return patient_id
            
        return None
    except Exception:
        return None