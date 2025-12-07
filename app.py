import sqlite3 as sq
import requests
import random
# Added 'flash' to imports for game messages
from flask import Flask, render_template, request, redirect, url_for, jsonify, session, flash
from forms import CocktailForm
from flask_wtf.csrf import CSRFProtect 
import bd 

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev' 

# --- ENABLE CSRF PROTECTION ---
csrf = CSRFProtect(app) 

# --- HELPER: Get Cocktail based on preference ---
def get_game_cocktail(alcohol_mode):
    try:
        if alcohol_mode == 'no':
            # 1. Get list of non-alcoholic drinks
            url_list = "https://www.thecocktaildb.com/api/json/v1/1/filter.php?a=Non_Alcoholic"
            resp = requests.get(url_list).json()
            # 2. Pick a random one from the list
            if not resp.get('drinks'): return None
            random_drink = random.choice(resp['drinks'])
            drink_id = random_drink['idDrink']
            # 3. Get full details by ID
            url_detail = f"https://www.thecocktaildb.com/api/json/v1/1/lookup.php?i={drink_id}"
            data = requests.get(url_detail).json()
            return data['drinks'][0]
        else:
            # Standard Random (Alcohol included)
            url = "https://www.thecocktaildb.com/api/json/v1/1/random.php"
            data = requests.get(url).json()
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
        
        # Simple verification
        if username == 'admin' and password == '1234':
            session['user_id'] = username 
            return redirect(url_for('index'))
        else:
            error = 'Identifiants invalides. Essayez: admin / 1234'
    return render_template('login.html', error=error)

# --- ROUTE : DECONNEXION ---
@app.route('/logout')
def logout():
    session.clear() # Clears user and game data
    return redirect(url_for('login'))

# --- PAGE D'ACCUEIL ---
@app.route('/')
def index():
    user = session.get('user_id')
    return render_template('index.html', user=user)

# --- NOUVEAU : CONFIGURATION DU JEU (Difficulty/Mode) ---
@app.route('/setup', methods=['GET', 'POST'])
def setup():
    if request.method == 'POST':
        # 1. Save settings
        session['difficulty'] = request.form.get('difficulty') # 'easy' or 'hard'
        session['alcohol_mode'] = request.form.get('alcohol_mode') # 'yes' or 'no'
        
        # 2. Reset Game State
        session['score'] = 0
        session['round'] = 1
        session['max_rounds'] = 5 
        
        return redirect(url_for('game'))
        
    return render_template('setup.html')

# --- MISE À JOUR : JEU PRINCIPAL (BOUCLE) ---
@app.route('/game', methods=['GET', 'POST'])
def game():
    # 1. Check if game is over (Round > 5)
    if 'round' not in session or session['round'] > session.get('max_rounds', 5):
        return redirect(url_for('game_over'))
    
    # 2. Handle User Answer (POST)
    if request.method == 'POST':
        user_guess = request.form.get('guess', '').strip()
        target_name = request.form.get('target_name', '').strip()
        
        # Check Answer
        if user_guess.lower() == target_name.lower():
            session['score'] += 10
            flash(f"Bravo ! C'était bien le {target_name}. (+10 pts)", "success")
        else:
            flash(f"Raté ! La réponse était {target_name}.", "danger")
            
        # Next Round
        session['round'] += 1
        return redirect(url_for('game'))

    # 3. Fetch Data for Current Round (GET)
    cocktail = get_game_cocktail(session.get('alcohol_mode', 'yes'))
    
    if not cocktail:
        return "Erreur de connexion API", 500

    # Clean ingredients list
    ingredients = [
        cocktail[f"strIngredient{i}"]
        for i in range(1, 16)
        if cocktail.get(f"strIngredient{i}")
    ]

    return render_template('game.html', cocktail=cocktail, ingredients=ingredients)

# --- NOUVEAU : FIN DE PARTIE ---
@app.route('/game_over')
def game_over():
    final_score = session.get('score', 0)
    # Optional: Save score to DB here if you want
    return render_template('game_over.html', score=final_score)

# --- SEARCH PAGE (Old) ---
@app.route("/cocktails", methods=["GET", "POST"])
def cocktails():
    form = CocktailForm()
    cocktails_list = None 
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

# --- DB PAGE (Old) ---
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
            ORDER BY user.nom_du_joueur ASC
            """
    cur.execute(query)
    scores = cur.fetchall()
    con.close()
    return render_template('bd.html', scores=scores)

# --- SIMPLE TEST PAGE (Old) ---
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

if __name__ == "__main__":
    app.run(debug=True)