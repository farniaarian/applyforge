#!/usr/bin/env python3
"""
Bavarian Formula GPA Calculator for German University Admissions
Calculates German GPA equivalent for Iranian undergraduate degrees.
Formula: N = 1 + 3 * (N_max - N_d) / (N_max - N_min)
"""

import sys

def calculate_bavarian_gpa(grade_iranian, n_max=20.0, n_min=10.0):
    if not (n_min <= grade_iranian <= n_max):
        raise ValueError(f"Grade {grade_iranian} must be between passing grade ({n_min}) and max grade ({n_max})")
    
    german_gpa = 1.0 + 3.0 * ((n_max - grade_iranian) / (n_max - n_min))
    return round(german_gpa, 2)

def classify_german_grade(gpa):
    if gpa <= 1.5:
        return "Sehr Gut (Very Good / Excellent)"
    elif gpa <= 2.5:
        return "Gut (Good)"
    elif gpa <= 3.5:
        return "Befriedigend (Satisfactory)"
    elif gpa <= 4.0:
        return "Ausreichend (Sufficient / Pass)"
    else:
        return "Nicht Bestanden (Fail)"

def main():
    print("=" * 60)
    print("  German University GPA Converter (Modified Bavarian Formula)")
    print("=" * 60)
    
    applicant_grade = 15.67
    if len(sys.argv) > 1:
        try:
            applicant_grade = float(sys.argv[1])
        except ValueError:
            print("Invalid input; using default 15.67")
            
    german_grade = calculate_bavarian_gpa(applicant_grade)
    classification = classify_german_grade(german_grade)
    
    print(f"Iranian GPA:          {applicant_grade} / 20.00")
    print(f"German Equivalent:     {german_grade}")
    print(f"Classification:        {classification}")
    print("-" * 60)
    if german_grade <= 2.5:
        print(">> ELIGIBILITY STATUS: MEETS standard admission criteria (NC <= 2.5) for German public universities.")
    else:
        print(">> ELIGIBILITY STATUS: Above 2.5 cutoff; target NC-frei (open admission) or applied universities.")
    print("=" * 60)

if __name__ == "__main__":
    main()
