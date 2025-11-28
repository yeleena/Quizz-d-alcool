from flask import Flask, render_template, request, session, redirect, url_for
from forms import CocktailForm
import requests
import random

app = Flask(__name__)


@app.route('/')
def hello():
    return 'Hello World!'

if __name__ == '__main__':
    app.run(debug=True)


app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev'  # clé secrète pour les formulaires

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
            for c in cocktails:
                ingredients = []
                for i in range(1, 16):
                    ing = c.get(f"strIngredient{i}")
                    meas = c.get(f"strMeasure{i}")
                    if ing:
                        ingredients.append((ing, meas))
                c["ingredients"] = ingredients

        else:
            error = "Aucun cocktail trouvé."

    return render_template("cocktails.html", form=form, cocktails=cocktails, error=error)

if __name__ == "__main__":
    app.run(debug=True)

app.secret_key = "123456789"  # change la clé !

def get_random_cocktail():
    return requests.get("https://www.thecocktaildb.com/api/json/v1/1/random.php").json()["drinks"][0]

@app.route("/jeu", methods=["GET", "POST"])
def jeu():

    # Si PREMIÈRE VISITE → générer les 10 cocktails
    if "cocktails" not in session:
        session["cocktails"] = [get_random_cocktail() for _ in range(10)]
        session["index"] = 0

    cocktails = session["cocktails"]
    index = session["index"]
    current = cocktails[index]

    # Si on arrive après un POST → vérifier la réponse
    if request.method == "POST":
        choix = request.form.get("choix")
        correct = session["correct_ing"]

        # Passer au suivant
        session["index"] += 1

        if session["index"] >= 10:
            session.clear()
            return render_template("jeu_fin.html")

        return render_template("jeu_resultat.html",
                               choix=choix,
                               correct=correct)

    # ----------- LOGIQUE POUR AFFICHER LA QUESTION ------------

    # Générer la liste des ingrédients
    ingredients = []
    for i in range(1, 16):
        ing = current.get(f"strIngredient{i}")
        if ing:
            ingredients.append(ing)

    # Sélectionner l'ingrédient correct
    correct_ing = random.choice(ingredients)
    session["correct_ing"] = correct_ing  # ✔ SAUVEGARDÉ EN SESSION

    # Faux ingrédients
    fake_ingredients_list = [
        "Vodka", "Gin", "Rum", "Tequila", "Triple sec", "Lime juice",
        "Sugar syrup", "Mint", "Whiskey", "Kahlua", "Milk", "Pineapple juice"
    ]

    propositions = [correct_ing]
    while len(propositions) < 4:
        fake = random.choice(fake_ingredients_list)
        if fake not in propositions:
            propositions.append(fake)

    random.shuffle(propositions)

    session["propositions"] = propositions  # ✔ STOCKER AUSSI

    return render_template("jeu.html",
                           cocktail=current,
                           propositions=propositions,
                           index=index + 1)