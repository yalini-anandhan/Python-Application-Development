
def validate_student(data):

    if not isinstance(data, dict):
        return False, "Invalid JSON data"

    required_fields = ["name", "age", "course"]

    for field in required_fields:
        if field not in data:
            return False, f"{field} is required"

    if not isinstance(data["name"], str) or not data["name"].strip():
        return False, "Invalid student name"

    if not isinstance(data["age"], int) or isinstance(data["age"], bool):
        return False, "Age must be an integer"

    if data["age"] <= 0:
        return False, "Age must be greater than zero"

    if not isinstance(data["course"], str) or not data["course"].strip():
        return False, "Invalid course"

    return True, "Student data is valid"
