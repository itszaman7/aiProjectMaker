from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'unit_converter_secret'

DATABASE = 'converter.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    return conn.cursor()

def init_db(cursor):
    cursor.execute('''CREATE TABLE IF NOT EXISTS conversions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_value REAL NOT NULL,
        target_value REAL NOT NULL,
        from_unit TEXT NOT NULL,
        to_unit TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')

@app.route('/')
def index():
    units = {
        'length': [('meters', 1), ('kilometers', 0.001), ('feet', 3.28084)],
        'weight': [('grams', 1), ('kilograms', 0.001), ('pounds', 453.592)],
        'temperature': [('celsius', None)]
    }
    return render_template('index.html', units=units)

@app.route('/convert', methods=['POST'])
def convert():
    source_value = float(request.form['value'])
    from_unit, to_unit = request.form['from'], request.form['to']
    
    if from_unit == 'celsius' or to_unit == 'celsius':
        result = celsius_conversion(source_value, from_unit, to_unit)
    else:
        factor_map = {('meters', 'feet'): 3.28084, ('kilometers', 'miles'): 0.621371}
        key = (from_unit, to_unit) if (from_unit, to_unit) in factor_map else (to_unit, from_unit)
        result = source_value * next((f for k, f in [('meters','feet'), ('kilometers', 'miles')] if k == key), 1.0)

    cursor = get_db()
    cursor.execute('INSERT INTO conversions (source_value, target_value, from_unit, to_unit) VALUES (?, ?, ?, ?)',
                   source_value, result, from_unit, to_unit)
    
    flash(f'{from_unit} {source_value:.2f} → {to_unit} {result:.4f}')
    return redirect(url_for('index'))

def celsius_conversion(value, src, dst):
    if src == 'celsius':
        return value + 273.15 if dst != 'celsius' else value
    elif dst == 'celsius':
        return (value - 273.15) if src != 'celsius' else value
    return value

@app.route('/history')
def history():
    cursor = get_db()
    cursor.execute('SELECT * FROM conversions ORDER BY timestamp DESC LIMIT 50')
    rows = cursor.fetchall()
    return render_template('result.html', records=rows)

if __name__ == '__main__':
    with app.app_context():
        init_db(get_db())
    app.run(debug=True, port=5000)