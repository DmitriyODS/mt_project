import math
from os import path, makedirs
from datetime import datetime
from flask import Flask, session, render_template, request, redirect, url_for, jsonify, flash
from functions.configs import Json
from functions.database import Database

db = Database('main.db')
js = Json('config.json')

app = Flask('flask_folder')

app_config = js.read_config()

app.secret_key = app_config.get('secret_key')

db.init_db()

@app.route('/')
def index():
    logged = 'user_id' in session

    user_data = {}
    user_config = {}

    if logged:
        uid = session['user_id']
        if isinstance(uid, tuple):
            uid = uid[0]

        conn, cursor = db.get_connection()
        cursor.execute('SELECT user_name, user_family, user_mail, user_avatar, user_create_date, user_last_visit FROM users WHERE user_id = ?', (uid,))
        data = cursor.fetchone()
        db.connection_done(conn)

        user_config = js.open_user_config(uid)

        if data:
            user_data = dict(data)
        return render_template("index.html", is_auth=logged, **user_data, **user_config, **app_config)
    return render_template("index.html", is_auth=logged, **user_config, **app_config)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('index'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_mail = request.form.get('user_mail')
        user_password = request.form.get('user_password')

        conn, cursor = db.get_connection()
        cursor.execute('SELECT user_id FROM users WHERE user_mail = ? AND user_password = ?', (user_mail, user_password))
        user_id = cursor.fetchone()
        db.connection_done(conn)

        if user_id:
            session['user_id'] = user_id[0]
            last_visit = datetime.now().strftime('%d.%m.%Y, %H:%M.')

            conn, cursor = db.get_connection()
            cursor.execute("UPDATE users SET user_last_visit = ? WHERE id = ?", (last_visit, session['user_id']))
            db.connection_done(conn)

            return redirect(url_for('index'))
        else:
            flash('Неверный логин или пароль', 'error')
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user_mail = request.form.get('username')
        user_password = request.form.get('password')
        user_name = request.form.get('name')
        user_family = request.form.get('family')
        now = datetime.now().strftime('%d.%m.%Y, %H:%M.')
        user_last_visit = user_create_date = now

        conn, cursor = db.get_connection()
        try:
            cursor.execute('''
                INSERT INTO users 
                (user_mail, user_password, user_name, user_family, user_create_date, user_last_visit) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_mail, user_password, user_name, user_family, user_create_date, user_last_visit))

            conn.commit()
            session["user_id"] = cursor.lastrowid
        except Exception as e:
            print(f"Ошибка при регистрации: {e}")
            flash('Пользователь с таким email уже существует', 'error')
            return redirect(url_for('register'))
        finally:
            db.connection_done(conn)
        return redirect(url_for('index'))
    return render_template('register.html')

@app.route('/upload_avatar', methods=['POST'])
def upload_avatar():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    file = request.files.get('avatar_file')

    if file and file.filename != '':
        upload_folder = 'static'

        if not path.exists(upload_folder):
            makedirs(upload_folder, exist_ok=True)

        filename = path.join(upload_folder, f"{session['user_id']}.jpg")
        file.save(filename)

        db_path = filename.replace('\\', '/')

        conn, cursor = db.get_connection()
        cursor.execute('UPDATE users SET user_avatar = ? WHERE user_id = ?', (db_path, session['user_id']))
        db.connection_done(conn)

    return redirect(url_for('index') + '?tab=settings')

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Не авторизован'})

    user_name = request.form.get('user_name', '').strip()
    user_family = request.form.get('user_family', '').strip()
    user_mail = request.form.get('user_mail', '').strip()

    if not user_name or not user_family:
        return jsonify({'success': False, 'error': 'Имя и фамилия не могут быть пустыми'})

    uid = session['user_id']

    if user_mail:
        conn, cursor = db.get_connection()
        cursor.execute('SELECT user_id FROM users WHERE user_mail = ? AND user_id != ?', (user_mail, uid))
        existing = cursor.fetchone()
        db.connection_done(conn)
        if existing:
            return jsonify({'success': False, 'error': 'Этот email уже используется другим аккаунтом'})
        conn, cursor = db.get_connection()
        cursor.execute('UPDATE users SET user_name = ?, user_family = ?, user_mail = ? WHERE user_id = ?',
                       (user_name, user_family, user_mail, uid))
        db.connection_done(conn)
        return jsonify({'success': True, 'user_name': user_name, 'user_family': user_family, 'user_mail': user_mail})

    conn, cursor = db.get_connection()
    cursor.execute('UPDATE users SET user_name = ?, user_family = ? WHERE user_id = ?',
                   (user_name, user_family, uid))
    db.connection_done(conn)
    return jsonify({'success': True, 'user_name': user_name, 'user_family': user_family})

@app.route('/solve_quadratic', methods=['POST'])
def solve_quadratic():
    try:
        a = float(request.form.get('a', 0))
        b = float(request.form.get('b', 0))
        c = float(request.form.get('c', 0))
    except (ValueError, TypeError):
        return jsonify({'success': False, 'error': 'Некорректные значения коэффициентов'})

    if a == 0:
        return jsonify({'success': False, 'error': 'Коэффициент a не может быть равен 0 (иначе уравнение не квадратное)'})

    D = b ** 2 - 4 * a * c

    result = {
        'success': True,
        'a': a, 'b': b, 'c': c,
        'discriminant': round(D, 10),
    }

    if D > 0:
        x1 = (-b + math.sqrt(D)) / (2 * a)
        x2 = (-b - math.sqrt(D)) / (2 * a)
        result.update({'type': 'two_roots', 'x1': round(x1, 6), 'x2': round(x2, 6)})
    elif D == 0:
        x = -b / (2 * a)
        result.update({'type': 'one_root', 'x1': round(x, 6)})
    else:
        real = -b / (2 * a)
        imag = math.sqrt(-D) / (2 * a)
        result.update({'type': 'no_real_roots', 'real': round(real, 6), 'imag': round(imag, 6)})

    return jsonify(result)

app.run(port=5000, debug=True)
