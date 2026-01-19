# LevelUp by TSK Automations - Student CRM

A full-stack Student Relationship Management system with role-based access control for Admins and Mentors.

## Features

### Admin
- **Enrollment**: Multi-section form with course selection and file uploads (Photo, Aadhaar).
- **Payments**: Manage course fees, track payments, and auto-calculate payment status (Paid/Partial/Due).
- **Dashboard**: Real-time stats for total students, pending dues, and revenue.
- **Search**: Advanced filtering by ID, Name, or Mobile.

### Mentor
- **Student Roster**: View assigned students (excluding financial details).
- **Attendance**: Date-wise attendance tracking (Present/Absent).
- **Feedback**: Rate students on Technical, Practical, and Communication skills (1-5 scale).
- **Communication**: Integrated WhatsApp links for quick student contact.

## Prerequisites
- Python 3.8+
- MySQL Server 8.0+

## Installation

1.  **Clone the project** and navigate to the directory.

2.  **Install dependencies**:
    pip install -r requirements.txt

3.  **Database Setup**:
    - Log in to your MySQL terminal: `mysql -u root -p`
    - Run the schema script: `SOURCE schema.sql;`
    - This will create the database `levelup_crm`, all tables, and seed initial courses.

4.  **Configuration**:
    - Open `config.py` and update the `MYSQL_PASSWORD` if your local MySQL root password is different.
    - Default password in config is `password`.

## How to Run

1.  **Start the Flask server**:
    python app.py

2.  **Access the application**:
    Open `http://127.0.0.1:5000` in your browser.

## Usage Guide
1.  **Signup**: Create an account via `/signup` and choose your role (Admin or Mentor).
2.  **Login**: Use your credentials at `/login`.
3.  **Admin Flow**: 
    - Go to "Enroll Student".
    - Fill in details and select "IT Essential 360" courses.
    - Upload mock JPG/PDF files.
    - View the student in "Student Directory".
4.  **Mentor Flow**:
    - View student list.
    - Mark attendance for the current date.
    - Click "Profile" on any student to add Performance Feedback.

## Troubleshooting
- **File Upload Errors**: Ensure the `uploads/` folder exists (the script tries to create it automatically) and has write permissions.
- **DB Connection**: Ensure MySQL is running and the credentials in `config.py` match your setup.
- **JWT Errors**: If you get "Unauthorized", clear your browser's localStorage or log in again.
