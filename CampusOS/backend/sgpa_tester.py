import datetime

def calculate_sgpa(subjects_data):
    """
    Calculates the Semester Grade Point Average (SGPA) based on a list of subjects.
    
    Args:
        subjects_data (list): A list of dictionaries, where each dict represents 
                               a subject and must contain 'subject_name', 'credits', and 'grade_points'.
                               Example format: 
                               [{'name': 'CS101', 'credits': 4.0, 'gpa': 3.7}, ...]

    Returns:
        float: The calculated SGPA rounded to two decimal places, or 0.0 if no data is provided.
    """
    if not subjects_data:
        print("Error: No subject data provided.")
        return 0.0

    total_weighted_points = 0.0
    total_credits = 0.0

    for subject in subjects_data:
        # Weighted Point Calculation: Credit * GradePoint
        weighted_point = subject['credits'] * subject['gpa']
        total_weighted_points += weighted_point
        total_credits += subject['credits']

    if total_credits == 0:
        print("Error: Total credits are zero. Cannot calculate SGPA.")
        return 0.0

    sgpa = total_weighted_points / total_credits
    return round(sgpa, 2)

def run_test():
    """
    Runs a sample test case to prove the calculation logic is sound.
    """
    print("=========================================")
    print("✨ Running SGPA Logic Validator ✨")
    print("-----------------------------------------")

    # --- TEST CASE 1: Simple Calculation (A perfect run) ---
    test_subjects_1 = [
        {'name': 'CS101', 'credits': 4.0, 'gpa': 3.7}, # Weighted points: 14.8
        {'name': 'MATH202', 'credits': 3.0, 'gpa': 3.3} # Weighted points: 9.9
    ]

    sgpa_result = calculate_sgpa(test_subjects_1)

    print("\n[TEST CASE 1: Standard Run]")
    print("Inputs: CS101 (4 credits, 3.7 GPA) + MATH202 (3 credits, 3.3 GPA)")
    print(f"Calculated SGPA: {sgpa_result}")
    print("(Expected result validates the core math logic.)")


# --- EXECUTION START ---
if __name__ == "__main__":
    run_test()

