# Health: AI-Powered Healthcare & Blockchain EHR System

## 🚀 Overview
**Health** is an advanced healthcare management platform that integrates **Artificial Intelligence** and **Blockchain technology**. It allows patients to predict potential diseases based on symptoms, receive personalized health recommendations (medications, diets, workouts), and securely store their Electronic Health Records (EHR) using a decentralized blockchain implementation to ensure data integrity and security.

## 🧠 Problem It Solves
Traditional healthcare systems often face challenges with **data security**, **instant diagnostics**, and **record accessibility**.
- **Data Integrity**: Medical records are vulnerable to tampering; our **Blockchain** implementation ensures that EHRs remain immutable and verifiable.
- **Quick Diagnostics**: In many cases, patients need immediate health assessments. Our **AI model** provides instant disease predictions and actionable advice (precautions, medications, and diets).
- **Streamlined Care**: It connects Patients, Doctors, and Hospitals in a single ecosystem, facilitating better communication and record management.

## ⚙️ Features
- **🤖 AI Disease Prediction**: Predicts diseases from a list of user-provided symptoms using a trained Random Forest model.
- **⛓️ Blockchain EHR**: A custom blockchain system that stores medical records securely, ensuring transparency and preventing unauthorized changes.
- **📋 Personalized Recommendations**: Provides tailored advice on medications, diets, precautions, and physical activities for predicted conditions.
- **🏥 Role-Based Portals**: Dedicated interfaces for **Patients**, **Doctors**, and **Hospitals** to manage records and prescriptions.
- **📄 Secure Document Uploads**: Allows patients and doctors to upload and store EHR documents (PDF, DOC, DOCX).
- **💊 Prescription Management**: Enables doctors to digitally create and manage patient prescriptions.

## 🛠️ Tech Stack
- **Frontend**: HTML5, CSS3, Jinja2 Templates (Flask)
- **Backend**: Python, Flask
- **Database**: MySQL (for user authentication and general data storage)
- **Machine Learning**: Scikit-Learn (Random Forest, SVC), Pandas, NumPy
- **Blockchain**: Custom Python implementation using SHA-256 hashing and Proof-of-Work (PoW).
- **Tools**: Pickle (for model serialization), Werkzeug (for file security).

## 📂 Project Structure
- `app.py`: The core Flask application handling routes, AI predictions, and user interactions.
- `blockChain.py`: Implementation of the blockchain logic, including block creation and integrity verification.
- `medicine_recommendation.py`: Logic for disease prediction and recommendation generation.
- `models/`: Contains pre-trained ML models (`.pkl`) and health-related datasets (`.csv`).
- `templates/`: A comprehensive collection of HTML templates for all system portals and features.
- `blocks/`: Directory where individual blockchain blocks are stored as JSON files.
- `uploads/`: Storage for uploaded medical documents and EHR files.
- `EHR.sql`: SQL script to initialize the MySQL database schema.

## 🚀 Installation

```bash
# 1. Clone the repository
git clone https://github.com/ToXicK1/Electronic-Medical-Record
cd Electronic-Medical-Record

# 2. Set up the MySQL Database
# Create a database named 'EHR' and import the schema from EHR.sql
# Update the database credentials in app.py (MYSQL_USER, MYSQL_PASSWORD)

# 3. Install Python dependencies
pip install flask flask_mysqldb scikit-learn pandas numpy

# 4. Start the application
python app.py
```
