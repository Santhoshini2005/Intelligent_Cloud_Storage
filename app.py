from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory, Response
import sqlite3, os, csv, io
from datetime import datetime
from werkzeug.utils import secure_filename
app = Flask(__name__)
app.secret_key = 'smartstorage123'
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs('uploads', exist_ok=True)
# ---------- Database ----------
def get_db():
    conn = sqlite3.connect('database/storage.db')
    conn.row_factory = sqlite3.Row
    return conn
def init_db():
    conn = get_db()
    conn.execute('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, email TEXT, password TEXT, role TEXT)')
    conn.execute('CREATE TABLE IF NOT EXISTS files(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, filename TEXT, original_name TEXT, size INTEGER, tier TEXT, upload_date TEXT, access_count INTEGER DEFAULT 0)')
    conn.commit()
    conn.close()
init_db()
def save_csv(file, header, row):
    path = "dataset/" + file
    new = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(header)
        w.writerow(row)
# ---------- Helper Functions ----------
def get_tier(upload_date, access_count=0):
    try:
        uploaded = datetime.fromisoformat(str(upload_date))
    except:
        uploaded = datetime.now()
    days = (datetime.now() - uploaded).days
    if access_count <= 10:
        return 'Hot'
    elif access_count <=30:
        return 'Warm'
    return 'Cold'
def get_user_files():
    conn = get_db()
    if session.get('role') == 'admin':
        files = conn.execute('SELECT * FROM files ORDER BY id DESC').fetchall()
    else:
        files = conn.execute('SELECT * FROM files WHERE user_id=? ORDER BY id DESC', (session['user_id'],)).fetchall()
    conn.close()
    return [dict(f, tier=get_tier(f['upload_date'], f['access_count'] or 0), size_mb=round(f['size']/1048576, 2)) for f in files]
def tier_stats(files):
    stats = {}
    for tier in ['Hot', 'Warm', 'Cold']:
        selected = [f for f in files if f['tier'] == tier]
        stats[tier] = (len(selected), round(sum(f['size'] for f in selected)/1048576, 2))
    return stats
# ---------- DNN: File Tier Prediction ----------
def predict_tiers_dnn(files):
    if not files:
        return []
    import numpy as np
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Dense
    train_x, train_y = [], []
    for days in range(0, 121, 2):
        for size in [0.1, 1, 5, 20, 100]:
            train_x.append([days/120, min(size, 100)/100])
            train_y.append(0 if days <= 7 else 1 if days <= 30 else 2)
    model = Sequential([Dense(32, activation='relu', input_shape=(2,)), Dense(16, activation='relu'), Dense(3, activation='softmax')])
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy')
    model.fit(np.array(train_x), np.array(train_y), epochs=40, verbose=0)
    result = []
    for f in files:
        days = (datetime.now() - datetime.strptime(f['upload_date'], '%Y-%m-%d %H:%M:%S')).days
        pred = model.predict(np.array([[days/120, min(f['size_mb'], 100)/100]]), verbose=0)[0]
        result.append((['Hot', 'Warm', 'Cold'][int(pred.argmax())], round(float(pred.max())*100, 1)))
    return result
# ---------- Authentication ----------
@app.route('/')
def home():
    return redirect(url_for('login'))
def register_user(role, page):
    if request.method == 'POST':
        try:
            conn = get_db()
            conn.execute('INSERT INTO users(username,email,password,role) VALUES(?,?,?,?)', (request.form['username'], request.form['email'], request.form['password'], role))
            conn.commit()
            save_csv("users.csv", ["username","email","role","created_at"], [request.form.get('username'), request.form.get('email'), role, datetime.now()])
            conn.close()
            flash('Registered successfully. Login now.')
            return redirect(url_for('login', role=role))
        except:
            flash('Username already exists')
    return render_template(page)
@app.route('/register', methods=['GET', 'POST'])
def register():
    return register_user('user', 'register.html')
@app.route('/admin_register', methods=['GET', 'POST'])
def admin_register():
    return register_user('admin', 'admin_register.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        role = request.form['role']
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username=? AND password=? AND role=?', (request.form['username'], request.form['password'], role)).fetchone()
        conn.close()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            save_csv("login_history.csv", ["username","role","login_time","status"], [user['username'], role, datetime.now(), "success"])
            return redirect(url_for('admin_dashboard' if role == 'admin' else 'dashboard'))
        flash('Invalid username or password')
        return redirect(url_for('login', role=role))
    return render_template('login.html')
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
# ---------- User Pages ----------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session or session['role'] != 'user':
        return redirect(url_for('login', role='user'))
    files = get_user_files()
    stats = tier_stats(files)
    return render_template('dashboard.html', username=session.get('username', ''), files=files, total_files=len(files), hot=stats['Hot'][0], warm=stats['Warm'][0], cold=stats['Cold'][0], total_size=round(sum(f['size'] for f in files)/1048576, 2))
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'GET':
        return render_template('upload.html')
    file = request.files.get('file')
    if file and file.filename:
        name = secure_filename(file.filename)
        saved_name = f"{session['user_id']}_{int(datetime.now().timestamp())}_{name}"
        path = os.path.join(app.config['UPLOAD_FOLDER'], saved_name)
        file.save(path)
        conn = get_db()
        conn.execute('INSERT INTO files(user_id,filename,original_name,size,tier,upload_date) VALUES(?,?,?,?,?,?)', (session['user_id'], saved_name, name, os.path.getsize(path), 'Hot', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
        conn.close()
        save_csv("file_access.csv", ["username","filename","action","access_time"], [session.get('username'), name, "upload", datetime.now()])
        flash('File uploaded successfully')
    return redirect(url_for('dashboard'))
@app.route('/files')
def files():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    query = "SELECT id,user_id,original_name,ROUND(size/1048576.0,2),tier,upload_date,'',access_count FROM files"
    if session.get('role') == 'admin':
        rows = conn.execute(query + ' ORDER BY id DESC').fetchall()
    else:
        rows = conn.execute(query + ' WHERE user_id=? ORDER BY id DESC', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('files.html', files=rows)
@app.route('/storage')
def storage():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    stats = tier_stats(get_user_files())
    return render_template('storage.html', hot=stats['Hot'][0], warm=stats['Warm'][0], cold=stats['Cold'][0], hot_size=stats['Hot'][1], warm_size=stats['Warm'][1], cold_size=stats['Cold'][1])
@app.route('/cost')
def cost():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    stats = tier_stats(get_user_files())
    hot_cost = round(stats['Hot'][1]/1024*2.00, 4)
    warm_cost = round(stats['Warm'][1]/1024*1.00, 4)
    cold_cost = round(stats['Cold'][1]/1024*0.40, 4)
    return render_template('cost.html', hot_size=stats['Hot'][1], warm_size=stats['Warm'][1], cold_size=stats['Cold'][1], hot_cost=hot_cost, warm_cost=warm_cost, cold_cost=cold_cost, total_cost=round(hot_cost+warm_cost+cold_cost, 4), total_size=round(stats['Hot'][1]+stats['Warm'][1]+stats['Cold'][1], 2))
@app.route('/comparison')
def comparison():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    stats = tier_stats(get_user_files())
    total_mb = stats['Hot'][1] + stats['Warm'][1] + stats['Cold'][1]
    traditional = round(total_mb/1024*2.00, 4)
    optimized = round(stats['Hot'][1]/1024*2.00 + stats['Warm'][1]/1024*1.00 + stats['Cold'][1]/1024*0.40, 4)
    savings = round(traditional - optimized, 4)
    percent = round(savings/traditional*100, 2) if traditional else 0
    return render_template('comparison.html', username=session.get('username', ''), traditional_cost=traditional, optimized_cost=optimized, savings=savings, savings_percent=percent, localhost_cost=0, aws_cost=round(total_mb/1024*1.92, 4), gcp_cost=round(total_mb/1024*1.67, 4), total_size=round(total_mb, 2))
# ---------- LSTM: Future Storage Prediction ----------
@app.route('/prediction')
def prediction():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    import numpy as np
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense
    files = get_user_files()
    current_size = round(sum(f['size'] for f in files)/1048576, 2)
    monthly = [round(current_size*(0.35+0.65*i/11), 2) for i in range(12)] if current_size else [0.1]*12
    data = np.array(monthly, dtype=float)
    scale = data.max() if data.max() else 1
    scaled = data/scale
    X = np.array([scaled[i:i+3] for i in range(9)]).reshape(-1, 3, 1)
    y = np.array([scaled[i+3] for i in range(9)])
    model = Sequential([LSTM(32, input_shape=(3, 1)), Dense(1)])
    model.compile(optimizer='adam', loss='mse')
    model.fit(X, y, epochs=60, verbose=0)
    seq, future = list(scaled[-3:]), []
    for _ in range(12):
        nxt = max(float(model.predict(np.array(seq[-3:]).reshape(1, 3, 1), verbose=0)[0][0]), seq[-1])
        future.append(round(nxt*scale, 2))
        seq.append(nxt)
    aws_cost = [round(s/1024*1.92, 4) for s in future]
    gcp_cost = [round(s/1024*1.67, 4) for s in future]
    return render_template('prediction.html', current_size=current_size, predicted_6=future[5], predicted_12=future[11], total_files=len(files), avg_size=round(current_size/len(files), 2) if files else 0, growth=round((monthly[-1]-monthly[0])/11, 2), aws_year=round(sum(aws_cost), 4), gcp_year=round(sum(gcp_cost), 4), aws_cost=aws_cost[-1], gcp_cost=gcp_cost[-1])
# ---------- Reports ----------
@app.route('/reports')
def reports():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    files = get_user_files()
    stats = tier_stats(files)
    for f, (tier, confidence) in zip(files, predict_tiers_dnn(files)):
        f['predicted_tier'] = tier
        f['confidence'] = confidence
    total_cost = round(stats['Hot'][1]/1024*2.00 + stats['Warm'][1]/1024*1.00 + stats['Cold'][1]/1024*0.40, 4)
    return render_template('reports.html', files=files, total_files=len(files), total_size=round(sum(f['size'] for f in files)/1048576, 2), total_cost=total_cost, hot=stats['Hot'][0], warm=stats['Warm'][0], cold=stats['Cold'][0])
@app.route('/reports/download')
def download_report():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['File Name', 'Size (MB)', 'Tier', 'Upload Date'])
    for f in get_user_files():
        writer.writerow([f['original_name'], f['size_mb'], f['tier'], f['upload_date']])
    return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=storage_report.csv'})
# ---------- File Actions ----------
def send_file(file_id, download=False):
    conn = get_db()
    conn.execute('UPDATE files SET access_count=COALESCE(access_count,0)+1 WHERE id=?', (file_id,))
    conn.commit()
    file = conn.execute('SELECT * FROM files WHERE id=?', (file_id,)).fetchone()
    conn.close()
    return send_from_directory(app.config['UPLOAD_FOLDER'], file['filename'], as_attachment=download, download_name=file['original_name'])
@app.route('/download/<int:file_id>')
def download(file_id):
    return send_file(file_id, True)
@app.route('/view/<int:file_id>')
def view_file(file_id):
    return send_file(file_id)
@app.route('/delete/<int:file_id>')
def delete_file(file_id):
    conn = get_db()
    file = conn.execute('SELECT * FROM files WHERE id=?', (file_id,)).fetchone()
    if file:
        path = os.path.join(app.config['UPLOAD_FOLDER'], file['filename'])
        if os.path.exists(path):
            os.remove(path)
        conn.execute('DELETE FROM files WHERE id=?', (file_id,))
        conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard' if session.get('role') == 'admin' else 'dashboard'))
# ---------- Admin ----------
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('login', role='admin'))
    conn = get_db()
    users = conn.execute("SELECT * FROM users WHERE role !='admin'").fetchall()
    rows = conn.execute('SELECT files.*, users.username FROM files JOIN users ON files.user_id=users.id ORDER BY files.id DESC').fetchall()
    conn.close()
    files = [dict(f, tier=get_tier(f['upload_date'], f['access_count'] or 0)) for f in rows]
    return render_template('admin_dashboard.html', users=users, files=files,
        username=session.get('username', ''),
        total_cost=round(sum(f['size'] for f in files) / 1048576 / 1024 * 2.00, 4),
        total_users=len(users), total_files=len(files),
        hot=sum(1 for f in files if f['tier'] == 'Hot'),
        warm=sum(1 for f in files if f['tier'] == 'Warm'),
        cold=sum(1 for f in files if f['tier'] == 'Cold'),
        total_size=sum(f['size'] for f in files))
if __name__ == '__main__':
    app.run(debug=True)