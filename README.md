# 🏆 VU Sports Society Management System

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![Flask Version](https://img.shields.io/badge/flask-3.0%2B-lightgrey)
![Status](https://img.shields.io/badge/status-Completed-success)

## 📌 Project Overview
This web application is developed as a **Final Year Project (FYP)** for **Virtual University (VU)**. The primary objective of this project is to digitalize and automate the manual processes of the VU Sports Society. It provides a centralized platform for students, staff, coaches, and administrators to seamlessly manage sports registrations, team formations, events, and performance tracking.

## ✨ Key Features

### 🔐 Role-Based Access Control
The system features a strict hierarchy with three distinct roles:
1. **Administrator:** The super-user who manages sports categories, assigns coaches, generates reports, and oversees the entire system.
2. **Coach:** Manages specific assigned sports, approves participant requests, creates teams, and schedules events/matches.
3. **Participant (Student/Staff):** Can register for a maximum of 2 sports, view leaderboards, and communicate via the notice board.

### 🛡️ Two-Tier Approval Logic
To maintain the integrity of the society:
- **Coaches** must be approved by the **Admin** before they can log in.
- **Participants** must be approved by their respective **Coach** to gain access to their dashboards.

### ⚙️ Core Functionalities
- **Profile Management:** Users can dynamically update their expertise and past achievements.
- **Smart Enrolment:** Automated backend logic restricts participants from enrolling in more than 2 sports.
- **Team Management:** Coaches can seamlessly create teams and manage player rosters.
- **Notice Board:** A built-in communication hub for society-wide announcements.
- **Live Leaderboard:** Tracks and displays team rankings based on match wins.

## 🛠️ Technology Stack
- **Backend:** Python, Flask framework
- **Database:** SQLite (managed via Flask-SQLAlchemy)
- **Authentication:** Flask-Login, Flask-Bcrypt (for secure password hashing)
- **Frontend:** HTML5, CSS3, Bootstrap 5 (Responsive UI)

## 🚀 Installation & Setup

Follow these simple steps to run the project directly on your machine:

### 1. Clone the Repository
Open your terminal or command prompt and run:
```bash
git clone [https://github.com/haroonsardar/vu_sports_society.git](https://github.com/haroonsardar/vu_sports_society.git)
cd vu_sports_society
2. Install Required Libraries
Make sure Python is installed on your system. Run the following command to install all necessary packages:

Bash
pip install Flask Flask-SQLAlchemy Flask-Login Flask-Bcrypt
3. Run the Application
Start the Flask server by running:

Bash
python app.py
Note: The database.db file will be automatically generated upon running the application for the first time.

4. Access the Web App
Open your web browser and navigate to:

[http://127.0.0.1:5000/](http://127.0.0.1:5000/)
👨‍💻 Credits & Acknowledgements
Developer: Haroon Sardar

Supervisor: Abdur Rafay

Institution: Virtual University (VU)

This project was built to promote physical activity, sportsmanship, and a healthy lifestyle among the students and staff through automated technological solutions.