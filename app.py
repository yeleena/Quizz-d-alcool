"""
Cocktail Guessing Game - Main Application.
This file handles the Flask routes, database connections, and game logic.
"""
import sqlite3 as sq
import random
import requests
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_wtf.csrf import CSRFProtect
from forms import CocktailForm
import bd

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev_secret_key_neon_party'
app.config['SESSION_TYPE'] = 'filesystem'

# --- ENABLE CSRF PROTECTION ---
csrf = CSRFProtect(app)

# --- DATABASE HELPER ---
DB_NAME = 'table_des_scores'

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    con = sq.connect(DB_NAME, check_same_thread=False)
    con.row_factory = sq.Row
    return con

# --- HELPER: Get Cocktail based on Mode (Random, Theme, or Soft) ---
def get_game_cocktail(game_mode):
    """Fetches a random cocktail API data based on the selected mode."""
    try:
        url = ""

        if game_mode == 'random':
            # 1. Totally Random
            url = "https://www.thecocktaildb.com/api/json/v1/1/random.php"
            data = requests.get(url).json()
            return data['drinks'][0]

        if game_mode == 'Non_Alcoholic':
            # 2. Non Alcoholic Filter
            url = "https://www.thecocktaildb.com/api/json/v1/1/filter.php?a=Non_Alcoholic"

        else:
            # 3. Specific Theme (Category)
            # We use 'c' parameter for Category filter
            url = f"https://www.thecocktaildb.com/api/json/v1/1/filter.php?c={game_mode}"

        # Logic for filtered lists (Themes or Non-Alc):
        # The filter API only returns ID, Name, and Image. We need to fetch full details.
        resp = requests.get(url).json()

        if not resp.get('drinks'):
            return None

        # Pick a random drink ID from the filtered list
        random_drink = random.choice(resp['drinks'])
        drink_id = random_drink['idDrink']

        # Fetch full details (Ingredients, Instructions) by ID
        url_detail = f"https://www.thecocktaildb.com/api/json/v1/1/lookup.php?i={drink_id}"
        data = requests.get(url_detail).json()
        return data['drinks'][0]

    except requests.RequestException as e:
        print(f"API Error: {e}")
        return None

# --- ROUTES ---

@app.route('/')
def index():
    """Renders the home page."""
    return render_template('index.html')

@app.route('/init_game', methods=['POST'])
def init_game():
    """Initializes the session variables for a new game round."""
    # 1. Capture Form Data
    difficulty = request.form.get('difficulty')
    sans_alcool = request.form.get('sans_alcool') # 'on' or None
    theme = request.form.get('theme') # 'Cocktail', 'Shot', etc.

    # 2. Determine Game Mode Priority
    # "Sans Alcool" overrides specific themes for safety
    if sans_alcool:
        session['game_mode'] = 'Non_Alcoholic'
    elif theme and theme != 'random':
        session['game_mode'] = theme
    else:
        session['game_mode'] = 'random'

    # 3. Store Settings
    session['difficulty'] = difficulty
    session['score'] = 0
    session['round'] = 1
    session['max_rounds'] = 5

    return redirect(url_for('game'))

@app.route('/game', methods=['GET', 'POST'])
def game():
    """Main game loop: handles guesses and fetches new rounds."""
    # Check Game State
    if 'round' not in session:
        return redirect(url_for('index'))
    if session['round'] > session.get('max_rounds', 5):
        return redirect(url_for('game_over'))

    # Handle User Guess (Cocktail Name)
    if request.method == 'POST':
        user_guess = request.form.get('guess', '').strip()
        target_name = request.form.get('target_name', '').strip()

        if user_guess.lower() == target_name.lower():
            session['score'] += 10
            flash(f"Bravo ! C'était bien le {target_name}. (+10 pts)", "success")
        else:
            flash(f"Raté ! La réponse était {target_name}.", "danger")

        session['round'] += 1
        return redirect(url_for('game'))

    # Fetch Data for New Round
    cocktail = get_game_cocktail(session.get('game_mode', 'random'))

    if not cocktail:
        flash("Erreur API. Retour au menu.", "warning")
        return redirect(url_for('index'))

    # Extract Ingredients (API stores them as strIngredient1, strIngredient2...)
    ingredients = [
        cocktail[f"strIngredient{i}"]
        for i in range(1, 16)
        if cocktail.get(f"strIngredient{i}")
    ]

    return render_template('game.html', cocktail=cocktail, ingredients=ingredients)

@app.route('/game_over')
def game_over():
    """Renders the game over screen."""
    final_score = session.get('score', 0)
    return render_template('game_over.html', score=final_score)

@app.route('/save_score', methods=['POST'])
def save_score():
    """Saves the player's score and pseudo to the database."""
    score = request.form.get('final_score')
    pseudo = request.form.get('pseudo')

    con = get_db_connection()
    cur = con.cursor()
    try:
        # Check if user exists, if not create them (Arcade style)
        cur.execute("SELECT id FROM user WHERE nom_du_joueur = ?", (pseudo,))
        row = cur.fetchone()
        if row:
            user_id = row['id']
        else:
            cur.execute("INSERT INTO user (nom_du_joueur) VALUES (?)", (pseudo,))
            user_id = cur.lastrowid

        # Insert Score
        cur.execute(
            "INSERT INTO tableau_des_scores (id_joueur, score, cocktail_a_deviner) VALUES (?, ?, ?)",
            (user_id, score, 'ArcadeSession')
        )
        con.commit()
        flash("Score enregistré !", "success")
    except sq.Error as e:
        con.rollback()
        print(f"DB Error: {e}")
    finally:
        con.close()

    return redirect(url_for('db'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handles user login."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Admin Backdoor
        if username == 'admin' and password == '1234':
            session['user_id'] = username
            return redirect(url_for('index'))

        # DB Check
        con = get_db_connection()
        cur = con.cursor()
        cur.execute("SELECT * FROM user WHERE nom_du_joueur = ? AND mdp = ?", (username, password))
        user = cur.fetchone()
        con.close()

        if user:
            # Add password check here if your DB has passwords
            session['user_id'] = username
            return redirect(url_for('index'))
        else:
            flash('Utilisateur inconnu.', 'danger')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handles user registration."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        if password != confirm:
            flash("Mots de passe différents.", "warning")
            return redirect(url_for('register'))

        con = get_db_connection()
        cur = con.cursor()
        try:
            cur.execute("INSERT INTO user (nom_du_joueur, mdp) VALUES (?, ?)", (username, password))
            con.commit()
            flash("Compte créé !", "success")
            return redirect(url_for('login'))
        except sq.Error:
            flash("Erreur ou pseudo déjà pris.", "danger")
        finally:
            con.close()

    return render_template('register.html')

@app.route('/logout')
def logout():
    """Logs out the current user."""
    session.clear()
    return redirect(url_for('login'))

@app.route('/db')
def db():
    """Displays the scoreboard."""
    con = get_db_connection()
    cur = con.cursor()
    # Initialize DB if needed
    bd.creaBdUser(cur)
    bd.creaBD(cur)
    con.commit()

    query = """
            SELECT user.nom_du_joueur, tableau_des_scores.score 
            FROM tableau_des_scores
            INNER JOIN user ON tableau_des_scores.id_joueur = user.id
            ORDER BY tableau_des_scores.score DESC
            """
    cur.execute(query)
    scores = cur.fetchall()
    con.close()
    return render_template('bd.html', scores=scores)

@app.route("/cocktails", methods=["GET", "POST"])
def cocktails():
    """Handles the search functionality."""
    form = CocktailForm()
    cocktails_list = None
    if form.validate_on_submit():
        url = "https://www.thecocktaildb.com/api/json/v1/1/search.php"
        try:
            r = requests.get(url, params={"s": form.name.data}).json()
            cocktails_list = r.get("drinks")
        except requests.RequestException:
            pass
    return render_template("cocktails.html", form=form, cocktails=cocktails_list)

API_URL = "https://www.thecocktaildb.com/api/json/v1/1/random.php"
# ---------------- API ----------------
def get_random_cocktail():
    try:
        response = requests.get(API_URL, timeout=2)
        data = response.json()
        if data and data.get("drinks"):
            drink = data["drinks"][0]

            # Extraction propre
            ingredients = [
                drink.get(f"strIngredient{i}")
                for i in range(1, 16)
                if drink.get(f"strIngredient{i}")
            ]

            if not ingredients:
                return None

            return {
                "name": drink["strDrink"],
                "thumb": drink["strDrinkThumb"],
                "ingredients": ingredients
            }

    except Exception:
        return None



# ---------------- JEU (QUESTION) ----------------
@app.route("/jeu", methods=["GET", "POST"])
@csrf.exempt  # <-- AJOUT DE CETTE LIGNE
def jeu():

    # --------- CHOIX DU NIVEAU ---------
    if request.method == "POST" and "difficulty" in request.form:
        session.clear()     # NOUVELLE PARTIE
        session["difficulty"] = request.form.get("difficulty", "easy")

    difficulty = session.get("difficulty", "easy")

    # --------- PARAMÈTRES PAR NIVEAU ---------
    if difficulty == "easy":
        nb_propositions = 4
        nb_cocktails = 5
        fake_ingredients = ["Vodka", "Gin", "Rum", "Tequila"]

    elif difficulty == "medium":
        nb_propositions = 4
        nb_cocktails = 10
        fake_ingredients = [
            "Vodka", "Gin", "Rum", "Tequila",
            "Triple sec", "Whiskey", "Mint", "Milk"
        ]

    else:  # hard
        nb_propositions = 6
        nb_cocktails = 15
        fake_ingredients = [
            "Campari", "Absinthe", "Falernum", "Cachaça",
            "Pisco", "Chartreuse", "Pastis", "Mezcal"
        ]

    # --------- INIT SESSION ---------
    if "cocktails" not in session:
        cocktails = []

        while len(cocktails) < nb_cocktails:
            c = get_random_cocktail()
            if c and c not in cocktails:
                cocktails.append(c)

        session["cocktails"] = cocktails
        session["index"] = 0
        session["score"] = 0

    cocktails = session["cocktails"]
    index = session["index"]

    # --------- FIN DE JEU ---------
    if index >= len(cocktails):
        score = session.get("score", 0)
        total = len(cocktails)
        bonnes_reponses = session.get("bonnes_reponses", 0)
        session.clear()
        return render_template("fin_jeu.html", score=score,bonnes_reponses=bonnes_reponses, total=total)

    current = cocktails[index]


    # --------- POST : réponse ---------
    if request.method == "POST" and "choix" in request.form:
        session["choix"] = request.form.get("choix")
        session["time_remaining"] = int(request.form.get("time_remaining", 0))
        session["index"] += 1
        return redirect(url_for("resultat"))

    # --------- GET : nouvelle question ---------
    correct = random.choice(current["ingredients"])
    session["correct"] = correct

    propositions = [correct]
    while len(propositions) < nb_propositions:
        f = random.choice(fake_ingredients)
        if f not in propositions and f not in current["ingredients"]:
            propositions.append(f)

        random.shuffle(propositions)

    return render_template(
        "jeu.html",
        cocktail={
            "strDrink": current["name"],
            "strDrinkThumb": current["thumb"]
        },
        propositions=propositions,
        index=index + 1,
        total_cocktails=len(cocktails),
        difficulty=difficulty,
        correct=correct
    )




# ---------------- RÉSULTAT ----------------
@app.route("/resultat", methods=['GET', 'POST'])
def resultat():
    choix = session.get("choix")
    correct = session.get("correct")
    time_remaining = session.get("time_remaining", 0)
    difficulty = session.get("difficulty", "easy")

    if not choix or not correct:
        return redirect(url_for("jeu"))

    # Déterminer le temps max selon la difficulté
    if difficulty == "easy":
        max_time = 20
        max_points = 20
    elif difficulty == "medium":
        max_time = 10
        max_points = 30
    else:  # hard
        max_time = 5
        max_points = 50

    question_score = 0
    is_timeout = (choix == "TIMEOUT")

    if not is_timeout and choix == correct:
        # Bonne réponse : calculer le score selon le temps restant
        # Plus on répond vite, plus on gagne de points
        question_score = round(max_points * (time_remaining / max_time))
        session["score"] = session.get("score", 0) + question_score
        #compteur de bonne réponse
        session["bonnes_reponses"] = session.get("bonnes_reponses", 0) + 1


    return render_template(
            "jeu_resultat.html",
            choix=choix,
            correct=correct,
            question_score=question_score,
            total_score=session.get("score", 0),
            time_remaining=time_remaining,
            is_timeout=is_timeout
        )



@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404



if __name__ == "__main__":
    app.run(debug=True)