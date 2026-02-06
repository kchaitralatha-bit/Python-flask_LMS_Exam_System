from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
import os
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "your_secret_key"  # Required for flashing messages

# Database Connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",  # Change to your MySQL username
    password="12345",  # Change to your MySQL password
    database="lms_system"
)
cursor = conn.cursor()

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# 🔐 Admin Login
@app.route('/admin/login', methods=['POST'])
def admin_login():
    username = request.form.get("username")
    password = request.form.get("password")

    cursor.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (username, password))
    admin = cursor.fetchone()

    if admin:
        flash("Login successful!", "success")
        return redirect(url_for('admin_dashboard'))

    flash("Invalid credentials!", "error")
    return redirect(url_for('home'))

# 🎓 Student Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])  # Hash password
        course = request.form['course']

        try:
            cursor.execute("INSERT INTO students (name, email, password, course) VALUES (%s, %s, %s, %s)", 
                           (name, email, password, course))
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except mysql.connector.Error as err:
            flash(f"Error: {err}", "danger")

    return render_template('register.html')

# 🔑 Student Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute("SELECT * FROM students WHERE email = %s", (email,))
        student = cursor.fetchone()

        if student and check_password_hash(student[3], password):  # Verify password
            session['student_id'] = student[0]
            session['student_name'] = student[1]
            flash("Login successful!", "success")
            return redirect(url_for('student_dashboard'))
        else:
            flash("Invalid email or password!", "danger")

    return render_template('login.html')

# 🚪 Logout
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

# 🏫 Admin Dashboard
@app.route('/admin-dashboard.html')
def admin_dashboard():
    return render_template('admin-dashboard.html')

# Add Materials Page
@app.route('/admin/add_materials')
def add_materials():
    return render_template('add_materials.html')

# Conduct Exam Page
@app.route('/admin/conduct_exam', methods=['GET'])
def conduct_exam():
    return render_template('conduct_exam.html')

# 📚 Upload Study Materials
@app.route('/admin/upload', methods=['POST'])
def upload_material():
    if 'file' not in request.files:
        flash("No file part", "error")
        return redirect(url_for('add_materials'))
    file = request.files['file']
    if file.filename == '':
        flash("No selected file", "error")
        return redirect(url_for('add_materials'))
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)

    title = request.form.get("title")
    description = request.form.get("description")

    cursor.execute("INSERT INTO materials (title, description, file_path) VALUES (%s, %s, %s)",
                   (title, description, file_path))
    conn.commit()
    flash("File uploaded successfully!", "success")
    return redirect(url_for('admin_dashboard'))

# 🎓 Student Dashboard
@app.route('/student-dashboard.html')
def student_dashboard():
    if 'student_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('login'))

    cursor.execute("SELECT * FROM materials")  # Fetch study materials
    materials = cursor.fetchall()

    cursor.execute("SELECT exam_id, exam_title, subject FROM exams ORDER BY created_at DESC")
    exams = cursor.fetchall()  # Fetch the latest exams

    return render_template('student-dashboard.html', materials=materials, exams=exams)

# 📜 Conduct Exam (Admin)
@app.route('/admin/create_exam', methods=['GET', 'POST'])
def create_exam():
    if request.method == 'POST':
        exam_title = request.form.get("exam_title")
        subject = request.form.get("subject")

        questions = request.form.getlist("question[]")
        options_a = request.form.getlist("option_a[]")
        options_b = request.form.getlist("option_b[]")
        options_c = request.form.getlist("option_c[]")
        options_d = request.form.getlist("option_d[]")
        correct_options = request.form.getlist("correct_option[]")
        explanations = request.form.getlist("explanation[]")

        try:
            # Insert Exam Details
            insert_exam_query = "INSERT INTO exam (exam_title, subject_name) VALUES (%s, %s)"
            cursor.execute(insert_exam_query, (exam_title, subject))
            conn.commit()
            exam_id = cursor.lastrowid  # Get the newly inserted exam ID

            # Insert Questions into Database
            insert_question_query = """
            INSERT INTO questions (exam_id, question_text, option_a, option_b, option_c, option_d, correct_option, explanation) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """

            for i in range(len(questions)):
                cursor.execute(insert_question_query, (
                    exam_id, questions[i], options_a[i], options_b[i], options_c[i], options_d[i], correct_options[i], explanations[i]
                ))

            conn.commit()
            flash("Exam Created Successfully!", "success")
            return redirect(url_for('admin_dashboard'))

        except mysql.connector.Error as err:
            conn.rollback()
            flash(f"Error: {err}", "danger")

    return render_template('create_exam.html')

# 📝 Attempt Exam (Student)
@app.route('/student/exam/<int:exam_id>')
def attempt_exam(exam_id):
    cursor.execute("SELECT * FROM exams WHERE exam_id = %s", (exam_id,))
    exam = cursor.fetchone()
    
    if not exam:
        flash("Exam not found!", "error")
        return redirect(url_for('student_dashboard'))
    
    return render_template('attempt_exam.html', exam=exam)

# 📝 Submit Exam (Student)
@app.route('/student/exam/<int:exam_id>/submit', methods=['POST'])
def submit_exam(exam_id):
    if 'student_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('login'))

    student_id = session['student_id']
    student_name = session['student_name']

    print("DEBUG: Received Form Data ->", request.form)

    # Get the selected answer
    selected_answer = request.form.get("answer")

    if not selected_answer:
        flash("❌ No answer selected! Please choose an option.", "error")
        return redirect(url_for('attempt_exam', exam_id=exam_id))

    # Fetch the correct answer from the database
    cursor.execute("SELECT exam_title, correct_option, explanation FROM exams WHERE exam_id = %s", (exam_id,))
    exam = cursor.fetchone()

    if not exam:
        flash("Exam not found!", "error")
        return redirect(url_for('student_dashboard'))

    exam_title, correct_option, explanation = exam

    print(f"DEBUG: Correct Answer from DB - {correct_option}")

    # Convert answers to uppercase and compare
    selected_answer = selected_answer.strip().upper()
    correct_option = correct_option.strip().upper()

    print(f"DEBUG: Comparing {selected_answer} vs {correct_option}")

    is_correct = 1 if selected_answer == correct_option else 0

    # Store the response in the `results` table
    cursor.execute("""
        INSERT INTO results (exam_id, student_answer, is_correct) 
        VALUES (%s, %s, %s)
    """, (exam_id, selected_answer, is_correct))

    conn.commit()

    # Fetch total questions for this exam
    cursor.execute("SELECT COUNT(*) FROM exams WHERE exam_id = %s", (exam_id,))
    total_questions = cursor.fetchone()[0]

    # Count correct answers for the student
    cursor.execute("""
        SELECT COUNT(*) FROM results 
        WHERE exam_id = %s AND is_correct = 1
    """, (exam_id,))
    correct_answers = cursor.fetchone()[0]

    # 🚨 **DO NOT INCLUDE `score` in the INSERT statement**
    cursor.execute("""
        INSERT INTO student_performance (student_name, student_id, exam_id, total_questions, correct_answers)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
        total_questions = VALUES(total_questions), 
        correct_answers = VALUES(correct_answers)
    """, (student_name, student_id, exam_id, total_questions, correct_answers))

    conn.commit()

    # Store results in session for displaying in `exam_result.html`
    session['exam_result'] = {
        "exam_title": exam_title,
        "student_answer": selected_answer,
        "correct_option": correct_option,
        "explanation": explanation,
        "is_correct": is_correct,
        "total_questions": total_questions,
        "correct_answers": correct_answers
    }

    return redirect(url_for('exam_result', exam_id=exam_id))

# 📊 Student Exam Results
@app.route('/student/exam/<int:exam_id>/result')
def exam_result(exam_id):
    exam_result = session.get('exam_result', None)

    print(f"DEBUG: Session Exam Result: {exam_result}")  # Debugging

    if not exam_result:
        flash("No exam result found! Please attempt an exam first.", "error")
        return redirect(url_for('student_dashboard'))

    return render_template('exam_result.html', **exam_result)

@app.route('/admin/student_performance')
def student_performance():
    cursor.execute("""
        SELECT sp.student_id, s.name, e.exam_title, sp.total_questions, 
               sp.correct_answers, sp.incorrect_answers, sp.score
        FROM student_performance sp
        JOIN students s ON sp.student_id = s.student_id
        JOIN exams e ON sp.exam_id = e.exam_id
    """)
    
    performance_records = cursor.fetchall()
    
    return render_template('student_performance.html', records=performance_records)


if __name__ == '__main__':
    app.run(debug=True)


