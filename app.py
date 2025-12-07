import sqlite3 as sq
import requests
import random
# Added 'session' to imports
from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from forms import CocktailForm

# You need this package for the secure token in the HTML
from flask_wtf.csrf import CSRFProtect 

# Assuming 'bd' is a local python file you have
import bd 

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev'  # Keep this secret in production

# --- ENABLE CSRF PROTECTION ---
# This makes the <input type="hidden" name="csrf_token"> in your HTML work
csrf = CSRFProtect(app) 

API_URL = "https://www.thecocktaildb.com/api/json/v1/1/random.php"

def get_random_cocktail():
    try:
        response = requests.get(API_URL)
        data = response.json()
        return data['drinks'][0]
    except:
        return None

# --- ROUTE 1 : PAGE DE CONNEXION ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Simple verification (Hardcoded for now)
        if username == 'admin' and password == '1234':
            # SUCCESS: We store the user in the session
            session['user_id'] = username 
            return redirect(url_for('index')) # Redirect to Home after login
        else:
            error = 'Identifiants invalides. Essayez: admin / 1234'

    return render_template('login.html', error=error)

# --- ROUTE : DECONNEXION (New) ---
@app.route('/logout')
def logout():
    session.pop('user_id', None) # Remove user from session
    return redirect(url_for('login'))

# --- Page d'accueil ---
@app.route('/')
def index():
    # Pass the session user to the template so we can say "Hello Admin"
    user = session.get('user_id')
    return render_template('index.html', user=user)

# --- Page recherche de cocktails (API TheCocktailDB) ---
@app.route("/cocktails", methods=["GET", "POST"])
def cocktails():
    form = CocktailForm()
    cocktails_list = None # Renamed variable to avoid conflict with function name
    error = None

    if form.validate_on_submit():
        query = form.name.data
        url = "https://www.thecocktaildb.com/api/json/v1/1/search.php"
        try:
            response = requests.get(url, params={"s": query})
            data = response.json()
            if data.get("drinks"):
                cocktails_list = data["drinks"]
            else:
                error = "Aucun cocktail trouvé."
        except:
            error = "Erreur de connexion à l'API."

    return render_template("cocktails.html", form=form, cocktails=cocktails_list, error=error)

# --- Page base de données / scores ---
@app.route('/db', methods=['GET'])
def db():
    # CONNECT TO DB INSIDE THE ROUTE (Better practice for Flask)
    con = sq.connect('table_des_scores', check_same_thread=False)
    cur = con.cursor()

    # Re-initialize DB logic (optional, depends on your needs)
    bd.creaBdUser(cur)
    bd.testUser(cur)
    bd.creaBD(cur)
    bd.testBD(cur)
    con.commit()

    query = """
            SELECT user.nom_du_joueur, tableau_des_scores.score, tableau_des_scores.cocktail_a_deviner
            FROM tableau_des_scores
            INNER JOIN user ON tableau_des_scores.id_joueur = user.id
            ORDER BY user.nom_du_joueur ASC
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
        if ingredient_saisi.lower() == 'rhum':
            message = "Bon ingrédient !"
        else:
            message = "Mauvais ingrédient."
    return render_template('formulaire.html', message=message)

# --- Page de jeu principale (cocktail aléatoire) ---
@app.route('/game')
def game():
    cocktail = get_random_cocktail()
    if cocktail:
        ingredients = [
            cocktail[f"strIngredient{i}"]
            for i in range(1, 16)
            if cocktail.get(f"strIngredient{i}")
        ]
        return render_template('game.html', cocktail=cocktail, ingredients=ingredients)
    else:
        return "Erreur lors du chargement du cocktail."

if __name__ == "__main__":
    app.run(debug=True)