import sqlite3 as sq
import bd
import requests
import random
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask import Flask, render_template, request, redirect, url_for
from forms import CocktailForm
con = sq.connect('table_des_scores', check_same_thread=False)
cur = con.cursor()
from flask import Flask, render_template

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev'  # clé secrète pour les formulaires

API_URL = "https://www.thecocktaildb.com/api/json/v1/1/random.php"


def get_random_cocktail():
    response = requests.get(API_URL)
    data = response.json()
    return data['drinks'][0]


# --- ROUTE 1 : PAGE DE CONNEXION ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    
    # Si l'utilisateur clique sur "Se connecter"
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Vérification du mot de passe
        if username == 'admin' and password == '1234':
            return redirect(url_for('cocktails')) # Redirection vers la page cocktails
        else:
            error = 'Identifiants invalides. Essayez: admin / 1234'

    # Si on arrive juste sur la page, on affiche le formulaire (login.html)
    return render_template('login.html', error=error)

# --- Page d'accueil ---
@app.route('/')
def index():
    return render_template('index.html')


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

        if data.get("drinks"):
            cocktails = data["drinks"]
        else:
            error = "Aucun cocktail trouvé."

    return render_template("cocktails.html", form=form, cocktails=cocktails, error=error)


# --- Page base de données / scores (brut depuis la table) ---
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


# --- Page avec le formulaire simple (test ingrédient) ---
@app.route('/jeu', methods=['GET', 'POST'])
def jeu():
    message = None

    if request.method == 'POST':
        ingredient_saisi = request.form.get('ingredient', '')

        # Logique très simple pour tester (à améliorer plus tard)
        if ingredient_saisi.lower() == 'rhum':
            message = "Bon ingrédient !"
        else:
            message = "Mauvais ingrédient."

    return render_template('formulaire.html', message=message)

# --- Page de jeu principale (cocktail aléatoire) ---
@app.route('/game')
def game():
    cocktail = get_random_cocktail()
    # On récupère les ingrédients non nuls
    ingredients = [
        cocktail[f"strIngredient{i}"]
        for i in range(1, 16)
        if cocktail.get(f"strIngredient{i}")
    ]
    return render_template('game.html', cocktail=cocktail, ingredients=ingredients)

if __name__ == "__main__":
    app.run(debug=True)