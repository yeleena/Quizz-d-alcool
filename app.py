import sqlite3 as sq
import bd

from flask import Flask, render_template, request

# --- Connexion à la base ---
con = sq.connect('table_des_scores', check_same_thread=False)
cur = con.cursor()

app = Flask(__name__)


# --- Page base de données / scores ---
@app.route('/db', methods=['GET'])
def db():
    bd.creaBD(cur)
    bd.testBD(cur)

    con.commit()
    cur.execute("SELECT * FROM tableau_des_scores")
    scores = cur.fetchall()
    return render_template('bd.html', scores=scores)


# --- Page avec le formulaire (jeu / test ingrédient) ---
@app.route('/jeu', methods=['GET', 'POST'])
def jeu():
    message = None

    if request.method == 'POST':
        # Récupère ce que l'utilisateur a écrit dans le champ "ingredient"
        ingredient_saisi = request.form.get('ingredient', '')

        # Logique très simple pour tester (tu changeras plus tard)
        if ingredient_saisi.lower() == 'rhum':
            message = "Bon ingrédient !"
        else:
            message = "Mauvais ingrédient."

    # On affiche la page HTML avec le formulaire
    return render_template('formulaire.html', message=message)


# --- Page d'accueil simple ---
@app.route('/')
def hello():
    return 'Hello World!'


if __name__ == '__main__':
    app.run(debug=True)
