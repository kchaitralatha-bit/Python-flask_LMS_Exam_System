# 🎓 Flask LMS & Online Examination System

## 🚀 Project Overview

This project is a **Flask-based Learning Management System (LMS)** that enables institutions to manage study materials and conduct online examinations through a web-based interface. The platform supports separate workflows for **students and administrators**, providing a structured and user-friendly digital learning environment.

The system allows administrators to upload learning materials, create exams, and analyze student performance, while students can register, log in, attempt exams, and view their results.

---

## 🎯 Objectives

* Build a secure web-based LMS using Flask
* Provide role-based access (Admin & Student)
* Enable online exam creation and assessment
* Allow students to attempt exams in real time
* Store and manage study materials digitally
* Display student performance analytics

---

## 🛠️ Technologies Used

* **Backend:** Python, Flask
* **Frontend:** HTML, CSS, Jinja Templates
* **Database:** SQLite (default) with optional MySQL support
* **Storage:** Local file system (`uploads/` folder)

---

## ✨ Key Features

### 👨‍💼 Admin Features

✔ Upload study materials (PDF, DOCX, PPTX)
✔ Create and manage exams
✔ View student performance reports
✔ Manage exam questions

### 👩‍🎓 Student Features

✔ User registration & login
✔ Access study materials
✔ Attempt online exams
✔ View exam results & performance

---

## 📂 Project Structure

```
Flask-LMS-Exam-System/
│── app.py
│
├── static/
│   └── images/
│       ├── bg.png
│       ├── bg_06.jpg
│       ├── bk.jpg
│       └── book.jpg
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── admin-dashboard.html
│   ├── student-dashboard.html
│   ├── create_exam.html
│   ├── attempt_exam.html
│   ├── exam_result.html
│   ├── student_performance.html
│   └── add_materials.html
│
└── uploads/
    └── (PDF, DOCX, PPTX study materials)
```

---

## 🖼️ Screenshots

*(Upload your images inside a `screenshots/` folder and replace these links.)*

```
screenshots/login.png
screenshots/student_dashboard.png
screenshots/admin_dashboard.png
screenshots/create_exam.png
screenshots/attempt_exam.png
screenshots/results.png
screenshots/materials_page.png
```

Example usage in GitHub:

```md
![Login Page](screenshots/login.png)
```

---

## 🗄️ Database (SQLite → MySQL)

### ✅ Default: SQLite (Local)

```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lms.db'
```

### ✅ Switch to MySQL (Production Recommended)

Install dependencies:

```bash
pip install flask-sqlalchemy mysqlclient
```

Create DB in MySQL:

```sql
CREATE DATABASE lms_db;
```

Update in `app.py`:

```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://username:password@localhost/lms_db'
```

---

## ▶️ How to Run Locally

```bash
git clone https://github.com/prajwalsprajwal/Flask-LMS-Exam-System.git
cd Flask-LMS-Exam-System
python -m venv venv
venv\Scripts\activate
pip install flask flask-sqlalchemy
python app.py
```

Open:

```
http://127.0.0.1:5000/
```

---

## 🚀 Deployment (Render / Heroku)

### 🔹 Render

Create `requirements.txt`:

```bash
pip freeze > requirements.txt
```

Ensure it contains:

```
flask
flask-sqlalchemy
gunicorn
```

Create `render.yaml`:

```yaml
services:
  - type: web
    name: flask-lms
    env: python
    buildCommand: "pip install -r requirements.txt"
    startCommand: "gunicorn app:app"
```

Deploy via: [https://render.com](https://render.com)

---

### 🔹 Heroku

Create `Procfile`:

```
web: gunicorn app:app
```

Then:

```bash
heroku login
heroku create flask-lms-exam
git push heroku main
```

---

## 👨‍💻 About the Creator

**Prajwal S**
Python & Web Developer

🔗 GitHub: [https://github.com/prajwalsprajwal](https://github.com/prajwalsprajwal)

---

## 📜 License

MIT License
