import sqlite3 as sq
def creaBD(cur):
    cur.execute('''CREATE TABLE IF NOT EXISTS tableau_des_scores(
                nom_du_joueur VARCHAR(100),
                score INTEGER,
                cocktail_a_deviner VARCHAR(100)
                )
                ''')

def testBD(cur):
    cur.execute('''DELETE FROM tableau_des_scores''')

    cur.execute(
        '''INSERT INTO tableau_des_scores VALUES(
        "Joueur test",
        0,
        "Cocktail Test"
        )'''
    )
    cur.execute(
        '''INSERT INTO tableau_des_scores VALUES(
        "Joueur test2",
        1,
        "Cocktail Test2"
        )'''
    )