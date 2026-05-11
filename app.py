
from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "quiz_secret"



def connect_db():
    conn = sqlite3.connect("quiz.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS quizzes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        created_by TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS questions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quiz_id INTEGER,
        question TEXT,
        option1 TEXT,
        option2 TEXT,
        option3 TEXT,
        option4 TEXT,
        correct_answer TEXT
    )
    """)

    conn.commit()
    conn.close()


create_tables()



@app.route('/')
def home():
    return render_template("index.html")



@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = connect_db()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users(username,password) VALUES(?,?)",
            (username, password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template("register.html")



@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = connect_db()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cur.fetchone()

        if user:
            session['username'] = username
            return redirect('/')

        return "Invalid Login"

    return render_template("login.html")



@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect('/')



@app.route('/create_quiz', methods=['GET', 'POST'])
def create_quiz():

    if request.method == 'POST':

        title = request.form['title']
        question = request.form['question']
        option1 = request.form['option1']
        option2 = request.form['option2']
        option3 = request.form['option3']
        option4 = request.form['option4']
        correct_answer = request.form['correct_answer']

        conn = connect_db()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO quizzes(title, created_by) VALUES(?, ?)",
            (title, session['username'])
        )

        quiz_id = cur.lastrowid

        cur.execute("""
        INSERT INTO questions
        (quiz_id, question, option1, option2, option3, option4, correct_answer)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            quiz_id,
            question,
            option1,
            option2,
            option3,
            option4,
            correct_answer
        ))

        conn.commit()
        conn.close()

        return redirect('/quizzes')

    return render_template("create_quiz.html")



@app.route('/quizzes')
def quizzes():

    conn = connect_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM quizzes")

    quizzes = cur.fetchall()

    return render_template("quiz_list.html", quizzes=quizzes)



@app.route('/take_quiz/<int:quiz_id>', methods=['GET', 'POST'])
def take_quiz(quiz_id):

    conn = connect_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM questions WHERE quiz_id=?",
        (quiz_id,)
    )

    questions = cur.fetchall()

    if request.method == 'POST':

        score = 0

        for q in questions:

            selected = request.form.get(str(q['id']))

            if selected == q['correct_answer']:
                score += 1

        return render_template(
            "result.html",
            score=score,
            total=len(questions)
        )

    return render_template(
        "take_quiz.html",
        questions=questions
    )



if __name__ == '__main__':
    app.run(debug=True)