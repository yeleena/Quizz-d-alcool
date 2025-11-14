import sqlite3 as sq
import bd
import requests

from flask import Flask, render_template, request
from forms import CocktailForm

# --- Connexion à la base ---
con = sq.connect('table_des_scores', check_same_thread=False)
cur = con.cursor()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev'  # clé secrète pour les formulaires


# --- Page recherche de cocktails (API TheCocktailDB) ---
@app.route("/cocktails", methods=["GET", "POST"])
def cocktails():
    form = CocktailForm()
    cocktails = None
    error = None

    if form.validate_on_submit():
        query = form.name.data
        url = "https://www.thecocktaildb.com/api/json/v1/1/search.php"
        response = requests.get(url, params={"s": query})
        data = response.json()

        if data["drinks"]:
            cocktails = data["drinks"]
        else:
            error = "Aucun cocktail trouvé."

    return render_template("cocktails.html", form=form, cocktails=cocktails, error=error)


# --- Page base de données / scores ---
@app.route('/db', methods=['GET'])
def db_page():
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


if __name__ == "__main__":
    app.run(debug=True)
