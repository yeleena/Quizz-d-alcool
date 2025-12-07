import sqlite3 as sq
import bd
import requests
import random

from flask import Flask, render_template, request, redirect, url_for, session
from forms import CocktailForm

# ---------------- CONFIG ----------------
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev'
app.secret_key = "123456789"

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

# ---------------- ACCUEIL ----------------
@app.route("/")
def index():
    return render_template("index.html")

# ---------------- LISTE COCKTAILS ----------------
@app.route("/cocktails", methods=["GET", "POST"])
def cocktails():
    form = CocktailForm()
    cocktails = None
    error = None

    if form.validate_on_submit():
        url = "https://www.thecocktaildb.com/api/json/v1/1/search.php"
        r = requests.get(url, params={"s": form.name.data}, timeout=2)
        data = r.json()

        if data.get("drinks"):
            cocktails = data["drinks"]
        else:
            error = "Aucun cocktail trouvé."

    return render_template("cocktails.html", form=form, cocktails=cocktails, error=error)

# ---------------- BASE DE DONNÉES ----------------
@app.route("/db")
def db():
    con = sq.connect("table_des_scores", check_same_thread=False)
    cur = con.cursor()

    bd.creaBdUser(cur)
    bd.creaBD(cur)

    cur.execute("""
                SELECT user.nom_du_joueur, tableau_des_scores.score, tableau_des_scores.cocktail_a_deviner
                FROM tableau_des_scores
                         INNER JOIN user ON tableau_des_scores.id_joueur = user.id
                ORDER BY user.nom_du_joueur
                """)

    scores = cur.fetchall()
    con.close()

    return render_template("bd.html", scores=scores)

# ---------------- JEU (QUESTION) ----------------
@app.route("/jeu", methods=["GET", "POST"])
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
        session.clear()
        return render_template("fin_jeu.html", score=score, total=total)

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
        difficulty=difficulty
    )



# ---------------- RÉSULTAT ----------------
@app.route("/resultat")
def resultat():
    choix = session.get("choix")
    correct = session.get("correct")
    time_remaining = session.get("time_remaining", 0)

    if not choix or not correct:
        return redirect(url_for("jeu"))

    question_score = 0
    if choix == correct:
        max_points = 10
        question_score = round(max_points * (time_remaining / 30))
        session["score"] += question_score

    total_score = session.get("score", 0)

    return render_template(
        "jeu_resultat.html",
        choix=choix,
        correct=correct,
        question_score=question_score,
        total_score=total_score,
        time_remaining=time_remaining
    )



@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404



# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
