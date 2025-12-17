import flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import sqlite3
import os
from dotenv import load_dotenv
from functools import wraps

load_dotenv()

app = flask.Flask(
    __name__,
    static_folder="static",
    static_url_path="/"
)
app.secret_key = os.getenv('PASSWORD')

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day"],
    storage_uri="memory://",
)

conn = sqlite3.connect('gifts.db')
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS gifts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        gift TEXT NOT NULL
    )
''')
conn.commit()
conn.close()


def require_login(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not flask.session.get('logged_in'):
            return {'error': 'Unauthorized'}, 401
        return f(*args, **kwargs)
    return decorated_function


@app.get("/")
@limiter.exempt
def index():
    return flask.send_from_directory("static", "index.html")


@app.post("/login")
@limiter.limit("5 per minute")
def login():
    data = flask.request.get_json()
    password = data.get('password')
    correct_password = os.getenv('PASSWORD', 'haxmas2025')
    
    if password == correct_password:
        flask.session['logged_in'] = True
        return {'success': True}, 200
    else:
        return {'success': False, 'error': 'Invalid password'}, 401


@app.post("/gifts")
@limiter.limit("1 per second")
@require_login
def create_gift():
    data = flask.request.get_json()
    name = data.get('name')
    gift = data.get('gift')

    conn = sqlite3.connect('gifts.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO gifts (name, gift) VALUES (?, ?)', (name, gift))
    conn.commit()
    conn.close()

    return '', 201


@app.get("/gifts")
@limiter.limit("1 per second")
@require_login
def get_gifts():
    conn = sqlite3.connect('gifts.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, gift FROM gifts')
    rows = cursor.fetchall()
    conn.close()

    gifts = [{'id': row[0], 'name': row[1], 'gift': row[2]} for row in rows]
    return flask.jsonify(gifts)


if __name__ == "__main__":
    app.run(debug=True)