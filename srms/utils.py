def calculate_grade(percentage):
    """Return (letter_grade, grade_points, status) based on percentage."""
    if percentage >= 90:
        return ('A+', 4.0, 'Pass')
    elif percentage >= 80:
        return ('A',  3.7, 'Pass')
    elif percentage >= 70:
        return ('B',  3.0, 'Pass')
    elif percentage >= 60:
        return ('C',  2.0, 'Pass')
    elif percentage >= 50:
        return ('D',  1.0, 'Pass')
    else:
        return ('F',  0.0, 'Fail')
