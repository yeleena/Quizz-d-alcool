import sqlite3 as sq

def creaBD(cur):
    cur.execute('''CREATE TABLE IF NOT EXISTS tableau_des_scores(
                                                                    id_score INTEGER PRIMARY KEY AUTOINCREMENT,
                                                                    id_joueur INTEGER,
                                                                    score INTEGER,
                                                                    cocktail_a_deviner VARCHAR(100),
                                                                    FOREIGN KEY (id_joueur) REFERENCES user(id)
                   )
                ''')

def creaBdUser(cur):
    cur.execute('''CREATE TABLE IF NOT EXISTS user(
                                                      id INTEGER PRIMARY KEY AUTOINCREMENT,
                                                      nom_du_joueur VARCHAR(100),
                                                      mdp VARCHAR(100)
                   )
                ''')

def testUser(cur):
    cur.execute('''DELETE FROM user''')
    cur.execute('''DELETE FROM sqlite_sequence WHERE name="user"''')

    cur.execute('''INSERT INTO user (nom_du_joueur, mdp) VALUES("Zoe", "mdpZ")''')
    cur.execute('''INSERT INTO user (nom_du_joueur, mdp) VALUES("Arthur", "mdpA")''')

def testBD(cur):
    cur.execute('''DELETE FROM tableau_des_scores''')
    cur.execute('''DELETE FROM sqlite_sequence WHERE name="tableau_des_scores"''')

    cur.execute('''INSERT INTO tableau_des_scores (id_joueur, score, cocktail_a_deviner)
                   VALUES(1, 25, "Mojito")''')
    cur.execute('''INSERT INTO tableau_des_scores (id_joueur, score, cocktail_a_deviner)
                   VALUES(2, 30, "Margarita")''')
    cur.execute('''INSERT INTO tableau_des_scores (id_joueur, score, cocktail_a_deviner)
                   VALUES(2, 50, "Gin Tonic")''')