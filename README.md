# TaskFlow – Project & Task Management App

A lightweight Trello/Jira-style board built with Flask + SQLite.

## Features
- User registration & login (password hashed with SHA-256)
- Dashboard with project stats
- Create / Edit / Delete projects
- Kanban board: To Do → In Progress → Done
- Create / Edit / Delete tasks with priority levels
- Drag-and-drop task status updates

## Tech Stack
| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, Flask 3.0 |
| Database | SQLite (database.db) |
| Frontend | HTML5, CSS3 (dark theme), Vanilla JS |

## Setup Instructions

### 1. Prerequisites
- Python 3.12+
- Git

### 2. Clone / Extract
```bash
cd taskflow
```

### 3. Create virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the app
```bash
python app.py
```

### 6. Open in browser
```
http://127.0.0.1:5000
```

## Folder Structure
```
taskflow/
├── app.py              # Flask routes & SQLite logic
├── database.db         # Auto-created on first run
├── requirements.txt
├── README.md
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   └── project.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## Future Improvements
- Task due dates & calendar view
- Team collaboration (assign tasks to users)
- File attachments
- Email notifications
- REST API + mobile app
