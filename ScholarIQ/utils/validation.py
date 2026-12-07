import re

def sanitize_string(val):
    if not val:
        return ""
    return str(val).strip()

def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(pattern, email))

def validate_student_data(data):
    errors = []
    if not sanitize_string(data.get('first_name')):
        errors.append("First name is required.")
    if not sanitize_string(data.get('last_name')):
        errors.append("Last name is required.")
    if not validate_email(data.get('email', '')):
        errors.append("Valid email address is required.")
    if not sanitize_string(data.get('department')):
        errors.append("Department is required.")
    if not sanitize_string(data.get('program')):
        errors.append("Program is required.")
    return errors
