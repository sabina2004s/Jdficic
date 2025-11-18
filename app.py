
from flask import Flask, render_template, request, redirect, g
import sqlite3

app = Flask(__name__)
DB = 'politeks.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB)
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.execute('CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER, stock INTEGER)')
    db.execute('CREATE TABLE IF NOT EXISTS sales (id INTEGER PRIMARY KEY, product_id INTEGER, qty INTEGER)')
    if db.execute('SELECT COUNT(*) FROM products').fetchone()[0] == 0:
        for i in range(1, 11):
            db.execute('INSERT INTO products (name, price, stock) VALUES (?, ?, ?)',
                       (f"Перчатки модель {i}", 100+i*10, 100))
    db.commit()

@app.route('/')
def index():
    db = get_db()
    products = db.execute('SELECT * FROM products').fetchall()
    return render_template('index.html', products=products)

@app.route('/sell/<int:pid>', methods=['POST'])
def sell(pid):
    qty = int(request.form['qty'])
    db = get_db()
    db.execute('INSERT INTO sales (product_id, qty) VALUES (?, ?)', (pid, qty))
    db.execute('UPDATE products SET stock = stock - ? WHERE id=?', (qty, pid))
    db.commit()
    return redirect('/')

if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True)
