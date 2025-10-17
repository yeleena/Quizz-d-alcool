from flask import Flask, render_template, request
from forms import CocktailForm
app = Flask(__name__)


@app.route('/')
def hello():
    return 'Hello World!'

if __name__ == '__main__':
    app.run(debug=True)


import requests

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
        else:
            error = "Aucun cocktail trouvé."

    return render_template("cocktails.html", form=form, cocktails=cocktails, error=error)

if __name__ == "__main__":
    app.run(debug=True)
