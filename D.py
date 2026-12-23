from flask import Flask, request, render_template_string, redirect, url_for, session
import sqlite3, os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-to-random-string")

DB = "users.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL
    )''')
    conn.commit()
    conn.close()

init_db()

STYLE = """
<style>
body{font-family:Tahoma,sans-serif;background:#f4f4f9;direction:rtl;text-align:right;margin:0}
.container{max-width:420px;margin:60px auto;background:#fff;padding:25px;border-radius:10px;box-shadow:0 0 15px rgba(0,0,0,.1)}
input{width:100%;padding:10px;margin:8px 0;box-sizing:border-box;border:1px solid #ccc;border-radius:6px}
button{width:100%;padding:10px;background:#4CAF50;color:#fff;border:none;border-radius:6px;cursor:pointer}
table{border-collapse:collapse;width:100%;background:#fff}
th,td{border:1px solid #ddd;padding:8px;text-align:center}
th{background:#4CAF50;color:#fff}
</style>
"""

FORM = STYLE + """
<div class="container"><h2>ثبت‌نام</h2>
<form method="POST" action="/register">
نام: <input name="name" required>
شماره: <input name="phone" required>
ایمیل: <input type="email" name="email" required>
رمز: <input type="password" name="password" required>
<button type="submit">ثبت‌نام</button>
</form>
<div style="text-align:center;margin-top:10px"><a href="/login">ورود</a></div>
</div>
"""

LOGIN = STYLE + """
<div class="container"><h2>ورود</h2>
<form method="POST" action="/login">
ایمیل: <input type="email" name="email" required>
رمز: <input type="password" name="password" required>
<button type="submit">ورود</button>
</form>
<div style="text-align:center;margin-top:10px"><a href="/">ثبت‌نام</a></div>
</div>
"""

DASH = STYLE + """
<div class="container"><h2>خوش آمدید {{name}}</h2>
<p>ایمیل: {{email}}</p><p>شماره: {{phone}}</p>
<div style="text-align:center;margin-top:10px"><a href="/logout">خروج</a></div>
</div>
"""

ADMIN = STYLE + """
<div style="margin:20px"><h2>پنل مدیریت</h2>
<table><tr><th>ID</th><th>نام</th><th>شماره</th><th>ایمیل</th></tr>
{% for u in users %}<tr><td>{{u[0]}}</td><td>{{u[1]}}</td><td>{{u[2]}}</td><td>{{u[3]}}</td></tr>{% endfor %}
</table></div>
"""

@app.route('/')
def index(): return render_template_string(FORM)

@app.route('/register', methods=['POST'])
def register():
    name=request.form['name']; phone=request.form['phone']
    email=request.form['email']; pw=request.form['password']
    conn=sqlite3.connect(DB); c=conn.cursor()
    try:
        c.execute("INSERT INTO users(name,phone,email,password_hash) VALUES(?,?,?,?)",
                  (name,phone,email,generate_password_hash(pw)))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close(); return "این ایمیل قبلاً ثبت شده است. <a href='/'>بازگشت</a>"
    conn.close(); return redirect('/login')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form['email']; pw=request.form['password']
        conn=sqlite3.connect(DB); c=conn.cursor()
        c.execute("SELECT id,name,phone,email,password_hash FROM users WHERE email=?", (email,))
        u=c.fetchone(); conn.close()
        if u and check_password_hash(u[4], pw):
            session.update(user_id=u[0], name=u[1], phone=u[2], email=u[3])
            return redirect('/dashboard')
        return "ایمیل یا رمز اشتباه است. <a href='/login'>تلاش مجدد</a>"
    return render_template_string(LOGIN)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect('/login')
    return render_template_string(DASH, name=session['name'], email=session['email'], phone=session['phone'])

@app.route('/logout')
def logout():
    session.clear(); return redirect('/')

@app.route('/admin')
def admin():
    conn=sqlite3.connect(DB); c=conn.cursor()
    c.execute("SELECT id,name,phone,email FROM users")
    users=c.fetchall(); conn.close()
    return render_template_string(ADMIN, users=users)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 8080)))
