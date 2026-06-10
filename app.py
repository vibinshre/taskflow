from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3, hashlib, os
from functools import wraps

app = Flask(__name__)
app.secret_key = 'taskflow_secret_key_2024'
DATABASE = 'database.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            description TEXT,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_name TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'todo',
            priority TEXT DEFAULT 'medium',
            project_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        );
    ''')
    conn.commit(); conn.close()

def hash_password(p): return hashlib.sha256(p.encode()).hexdigest()

def login_required(f):
    @wraps(f)
    def decorated(*a, **kw):
        if 'user_id' not in session: return redirect(url_for('login'))
        return f(*a, **kw)
    return decorated

@app.route('/', methods=['GET','POST'])
def login():
    if 'user_id' in session: return redirect(url_for('dashboard'))
    if request.method == 'POST':
        action = request.form.get('action')
        email = request.form.get('email','').strip()
        password = request.form.get('password','').strip()
        conn = get_db()
        if action == 'register':
            name = request.form.get('name','').strip()
            if not all([name, email, password]):
                flash('All fields are required.', 'error')
            else:
                try:
                    conn.execute('INSERT INTO users (name,email,password) VALUES (?,?,?)',
                                 (name, email, hash_password(password)))
                    conn.commit(); flash('Account created! Please log in.', 'success')
                except sqlite3.IntegrityError:
                    flash('Email already registered.', 'error')
        elif action == 'login':
            user = conn.execute('SELECT * FROM users WHERE email=? AND password=?',
                                (email, hash_password(password))).fetchone()
            if user:
                session['user_id'] = user['id']; session['user_name'] = user['name']
                conn.close(); return redirect(url_for('dashboard'))
            else:
                flash('Invalid email or password.', 'error')
        conn.close()
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear(); return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db(); uid = session['user_id']
    projects = conn.execute('SELECT * FROM projects WHERE user_id=? ORDER BY created_at DESC',(uid,)).fetchall()
    total = conn.execute('SELECT COUNT(*) FROM tasks t JOIN projects p ON t.project_id=p.id WHERE p.user_id=?',(uid,)).fetchone()[0]
    done  = conn.execute("SELECT COUNT(*) FROM tasks t JOIN projects p ON t.project_id=p.id WHERE p.user_id=? AND t.status='done'",(uid,)).fetchone()[0]
    conn.close()
    return render_template('dashboard.html', projects=projects, total_tasks=total, done_tasks=done)

@app.route('/project/create', methods=['POST'])
@login_required
def create_project():
    name = request.form.get('project_name','').strip()
    desc = request.form.get('description','').strip()
    if name:
        conn = get_db()
        conn.execute('INSERT INTO projects (project_name,description,user_id) VALUES (?,?,?)',
                     (name, desc, session['user_id']))
        conn.commit(); conn.close(); flash('Project created!','success')
    return redirect(url_for('dashboard'))

@app.route('/project/<int:pid>')
@login_required
def project(pid):
    conn = get_db()
    proj = conn.execute('SELECT * FROM projects WHERE id=? AND user_id=?',(pid,session['user_id'])).fetchone()
    if not proj: conn.close(); return redirect(url_for('dashboard'))
    tasks = conn.execute('SELECT * FROM tasks WHERE project_id=? ORDER BY created_at DESC',(pid,)).fetchall()
    conn.close()
    return render_template('project.html', project=proj,
        todo=[t for t in tasks if t['status']=='todo'],
        inprogress=[t for t in tasks if t['status']=='inprogress'],
        done=[t for t in tasks if t['status']=='done'])

@app.route('/project/<int:pid>/delete', methods=['POST'])
@login_required
def delete_project(pid):
    conn = get_db()
    conn.execute('DELETE FROM tasks WHERE project_id=?',(pid,))
    conn.execute('DELETE FROM projects WHERE id=? AND user_id=?',(pid,session['user_id']))
    conn.commit(); conn.close(); flash('Project deleted.','success')
    return redirect(url_for('dashboard'))

@app.route('/project/<int:pid>/edit', methods=['POST'])
@login_required
def edit_project(pid):
    name = request.form.get('project_name','').strip()
    desc = request.form.get('description','').strip()
    if name:
        conn = get_db()
        conn.execute('UPDATE projects SET project_name=?,description=? WHERE id=? AND user_id=?',
                     (name,desc,pid,session['user_id']))
        conn.commit(); conn.close(); flash('Project updated!','success')
    return redirect(url_for('project', pid=pid))

@app.route('/project/<int:pid>/task/create', methods=['POST'])
@login_required
def create_task(pid):
    name = request.form.get('task_name','').strip()
    if name:
        conn = get_db()
        conn.execute('INSERT INTO tasks (task_name,description,status,priority,project_id) VALUES (?,?,?,?,?)',
                     (name,request.form.get('description',''),request.form.get('status','todo'),request.form.get('priority','medium'),pid))
        conn.commit(); conn.close(); flash('Task created!','success')
    return redirect(url_for('project', pid=pid))

@app.route('/task/<int:tid>/edit', methods=['POST'])
@login_required
def edit_task(tid):
    name = request.form.get('task_name','').strip()
    pid  = request.form.get('project_id')
    if name:
        conn = get_db()
        conn.execute('UPDATE tasks SET task_name=?,description=?,status=?,priority=? WHERE id=?',
                     (name,request.form.get('description',''),request.form.get('status','todo'),request.form.get('priority','medium'),tid))
        conn.commit(); conn.close(); flash('Task updated!','success')
    return redirect(url_for('project', pid=pid))

@app.route('/task/<int:tid>/delete', methods=['POST'])
@login_required
def delete_task(tid):
    conn = get_db()
    task = conn.execute('SELECT project_id FROM tasks WHERE id=?',(tid,)).fetchone()
    pid = task['project_id'] if task else None
    conn.execute('DELETE FROM tasks WHERE id=?',(tid,))
    conn.commit(); conn.close(); flash('Task deleted.','success')
    return redirect(url_for('project', pid=pid))

@app.route('/task/<int:tid>/status', methods=['POST'])
@login_required
def update_task_status(tid):
    data = request.get_json()
    ns = data.get('status')
    if ns in ('todo','inprogress','done'):
        conn = get_db()
        conn.execute('UPDATE tasks SET status=? WHERE id=?',(ns,tid))
        conn.commit(); conn.close()
        return jsonify({'success':True})
    return jsonify({'success':False}), 400

if __name__ == '__main__':
    init_db(); app.run(debug=True)
