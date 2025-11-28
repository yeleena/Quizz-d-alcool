import sqlite3 as sq
import bd
from flask import Flask, render_template

app = Flask(__name__)

@app.route('/db', methods=['GET'])
def db():

    con = sq.connect('table_des_scores', check_same_thread=False)
    cur = con.cursor()

    bd.creaBdUser(cur)
    bd.testUser(cur)
    bd.creaBD(cur)
    bd.testBD(cur)

    con.commit()

    query = """
            SELECT user.nom_du_joueur, tableau_des_scores.score, tableau_des_scores.cocktail_a_deviner
            FROM tableau_des_scores
                     INNER JOIN user ON tableau_des_scores.id_joueur = user.id
            ORDER BY user.nom_du_joueur ASC \
            """

    cur.execute(query)
    scores = cur.fetchall()

    con.close()
    return render_template('bd.html', scores=scores)

@app.route('/')
def hello():
    return 'Hello World!'

if __name__ == '__main__':
    app.run(debug=True)