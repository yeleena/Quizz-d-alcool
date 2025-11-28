from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired

class CocktailForm(FlaskForm):
    name = StringField("Nom du cocktail", validators=[DataRequired()])
    letter = StringField("Nom de la letter")
    submit = SubmitField("Rechercher")
