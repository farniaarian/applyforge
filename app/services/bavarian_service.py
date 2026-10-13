"""
Backward Compatibility Wrapper for Grading Service
"""
from app.services.grading_service import calculate_destination_gpa

def calculate_bavarian_gpa(gpa: float, scale_max: float = 20.0, scale_min_pass: float = 10.0):
    res = calculate_destination_gpa(target_country="Germany", gpa=gpa, scale_max=scale_max, scale_min_pass=scale_min_pass)
    return {
        "original_gpa": res["original_gpa"],
        "scale_max": res["scale_max"],
        "scale_min_pass": res["scale_min_pass"],
        "german_gpa": res["numeric_grade"],
        "classification_de": res["classification"],
        "classification_fa": res["classification_fa"],
        "competitiveness": res["competitiveness"]
    }
