import sqlite3 as sq
import bd
con = sq.connect('table_des_scores',check_same_thread=False)
cur = con.cursor()

from flask import Flask, render_template
app = Flask(__name__)

@app.route('/db', methods=['GET'])
def db():
    bd.creaBD(cur)
    
    bd.testBD(cur)
    
    con.commit()
    cur.execute("SELECT * FROM tableau_des_scores") 
    scores = cur.fetchall() 
    return render_template('bd.html', scores=scores) 

@app.route('/')
def hello():
    return 'Hello World!'

if __name__ == '__main__':
    app.run(debug=True)