import sqlite3 as sq
con = sq.connect('table_des_scores',check_same_thread=False)
cur = con.cursor()

from flask import Flask, render_template
app = Flask(__name__)

@app.route('/db', methods=['GET'])
def db():
    cur.execute('''CREATE TABLE IF NOT EXISTS tableau_des_scores(
                nom_du_joueur VARCHAR(100),
                score INTEGER,
                cocktail_a_deviner VARCHAR(100)
                )
                ''')
    
    cur.execute('''DELETE FROM tableau_des_scores''')

    cur.execute(
        '''INSERT INTO tableau_des_scores VALUES(
        "Joueur test",
        0,
        "Cocktail Test"
        )'''
    )
    cur.execute(
        '''INSERT INTO tableau_des_scores VALUES(
        "Joueur test2",
        1,
        "Cocktail Test2"
        )'''
    )
    
    con.commit()
    cur.execute("SELECT * FROM tableau_des_scores") 
    scores = cur.fetchall() 
    return render_template('bd.html', scores=scores) 

@app.route('/')
def hello():
    return 'Hello World!'

if __name__ == '__main__':
    app.run(debug=True)