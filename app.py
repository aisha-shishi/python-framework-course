from flask import Flask , render_template , request, redirect, url_for,session
import sqlite3
import os 

app = Flask(__name__)
app.secret_key = 'your-secret-key'
DATABASE = os.path.join(app.root_path, 'messages.db')
def init_db():

    conn = sqlite3.connect(DATABASE)

    conn.execute('''
    CREATE TABLE IF NOT EXISTS messages(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL
    )
    ''')
    conn.commit ()
    conn.close()
    
    print ("Database created successfully")  
init_db()

@app.route("/")
def home():
    return render_template('index.html')

@app.route('/about',)
def about():
    return render_template ('about.html') 

@app.route('/contact',methods=['POST','GET'])
def contact ():
    if request.method=='POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']

        conn = sqlite3.connect(DATABASE)

        

        conn.execute(
            'INSERT INTO messages (name, email, message) VALUES (?, ?, ?)',
            (name, email, message)
        )

        conn.commit()
        conn.close()
        return "Message received successfully!"
    return render_template('contact.html')

@app.route('/edit/<int:message_id>', methods=['GET', 'POST'])
def edit_message(message_id):
    if not session.get('admin'):
        return redirect(url_for('login'))
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']

        cursor.execute(
            'UPDATE messages SET name = ?, email = ?, message = ? WHERE id = ?',
            (name, email, message, message_id)
        )

        conn.commit()
        conn.close()

        return redirect(url_for('messages'))

    cursor.execute(
        'SELECT * FROM messages WHERE id = ?',
        (message_id,)
    )
    saved_message = cursor.fetchone()

    conn.close()

    return render_template('edit_message.html', message=saved_message)
@app.route('/delete/<int:message_id>', methods=['POST'])
def delete_message(message_id):
    if not session.get('admin'):
        return redirect(url_for('login'))
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        'DELETE FROM messages WHERE id = ?',
        (message_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('messages'))
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == '1234':
            session['admin'] = True
            return redirect(url_for('messages'))

        else:
            return 'Invalid username or password'

    return render_template('login.html')
@app.route('/messages')
def messages():

    if not session.get('admin'):
        return redirect(url_for('login'))
    conn = sqlite3.connect(DATABASE)

    saved_messages = conn.execute(
        'SELECT * FROM messages'
    ).fetchall()

    conn.close()

    return render_template(
        'messages.html',
        messages=saved_messages
    )
@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('login'))
if __name__ == "__main__":
    
    app.run(debug=True)