
from flask import Flask, jsonify, request
from database import get_db_connection, create_database
from validators import validate_student
from functools import wraps

app = Flask(__name__)

# Development API key
API_KEY = "student-api-123"


# Authentication decorator
def require_api_key(function):

    @wraps(function)
    def decorated(*args, **kwargs):

        key = request.headers.get("X-API-Key")

        if key != API_KEY:
            return jsonify({
                "error": "Unauthorized access"
            }), 401

        return function(*args, **kwargs)

    return decorated


# HOME
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to Student Management REST API!",
        "status": "Running"
    })


# GET ALL STUDENTS
@app.route("/students", methods=["GET"])
def get_students():

    connection = get_db_connection()

    students = connection.execute(
        "SELECT * FROM students"
    ).fetchall()

    connection.close()

    return jsonify([dict(student) for student in students])


# GET STUDENT BY ID
@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):

    connection = get_db_connection()

    student = connection.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    connection.close()

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(dict(student))


# POST - ADD STUDENT
@app.route("/students", methods=["POST"])
@require_api_key
def add_student():

    data = request.get_json(silent=True)

    valid, message = validate_student(data)

    if not valid:
        return jsonify({"error": message}), 400

    connection = get_db_connection()

    cursor = connection.execute(
        """INSERT INTO students (name, age, course)
           VALUES (?, ?, ?)""",
        (
            data["name"].strip(),
            data["age"],
            data["course"].strip()
        )
    )

    connection.commit()

    student_id = cursor.lastrowid

    connection.close()

    return jsonify({
        "message": "Student added successfully",
        "id": student_id
    }), 201


# PUT - UPDATE STUDENT
@app.route("/students/<int:student_id>", methods=["PUT"])
@require_api_key
def update_student(student_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Valid JSON data is required"}), 400

    allowed_fields = ["name", "age", "course"]

    if any(field not in allowed_fields for field in data):
        return jsonify({"error": "Invalid student field"}), 400

    connection = get_db_connection()

    student = connection.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    if student is None:
        connection.close()
        return jsonify({"error": "Student not found"}), 404

    updated_data = {
        "name": data.get("name", student["name"]),
        "age": data.get("age", student["age"]),
        "course": data.get("course", student["course"])
    }

    valid, message = validate_student(updated_data)

    if not valid:
        connection.close()
        return jsonify({"error": message}), 400

    connection.execute(
        """UPDATE students
           SET name = ?, age = ?, course = ?
           WHERE id = ?""",
        (
            updated_data["name"].strip(),
            updated_data["age"],
            updated_data["course"].strip(),
            student_id
        )
    )

    connection.commit()
    connection.close()

    return jsonify({
        "message": "Student updated successfully"
    })


# DELETE - REMOVE STUDENT
@app.route("/students/<int:student_id>", methods=["DELETE"])
@require_api_key
def delete_student(student_id):

    connection = get_db_connection()

    cursor = connection.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    connection.commit()

    deleted = cursor.rowcount

    connection.close()

    if deleted == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({
        "message": "Student deleted successfully"
    })


# RUN APPLICATION
if __name__ == "__main__":

    create_database()

    app.run(debug=True)
