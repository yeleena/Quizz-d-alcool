from flask import Flask, render_template, request, redirect, url_for, jsonify
import requests
import random
import sqlite3

app = Flask(__name__)

API_URL = "https://www.thecocktaildb.com/api/json/v1/1/random.php"


def get_random_cocktail():
    response = requests.get(API_URL)
    data = response.json()
    return data['drinks'][0]


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/game')
def game():
    cocktail = get_random_cocktail()
    # Exemple : on envoie juste le nom et les ingrédients à la page
    ingredients = [cocktail[f"strIngredient{i}"] for i in range(1, 16) if cocktail[f"strIngredient{i}"]]
    return render_template('game.html', cocktail=cocktail, ingredients=ingredients)


@app.route('/score')
def score():
    # tu affiches ici le tableau des scores
    return render_template('score.html')


if __name__ == '__main__':
    app.run(debug=True)
