from flask import Flask, render_template, request, redirect, flash, url_for
from database import get_connection, create_tables

app = Flask(__name__)
app.secret_key = "super_secret_key"  # Required for flash messages

# créer la table au lancement
create_tables()

@app.route("/")
def index():
    conn = get_connection()
    users = conn.execute("SELECT * FROM users").fetchall()
    return render_template("index.html", users=users)

@app.post("/add")
def add_user():
    nom = request.form["nom"]
    email = request.form["email"]
    
    if not nom or not email:
        flash("Veuillez remplir tous les champs.", "error")
        return redirect("/")

    conn = get_connection()
    try:
        conn.execute("INSERT INTO users (nom, email) VALUES (?, ?)", (nom, email))
        conn.commit()
        flash("Utilisateur ajouté avec succès !", "success")
    except Exception as e:
        flash(f"Erreur lors de l'ajout (Email peut-être déjà pris) : {e}", "error")
        
    return redirect("/")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_user(id):
    conn = get_connection()
    
    if request.method == "POST":
        nom = request.form["nom"]
        email = request.form["email"]
        
        try:
            conn.execute("UPDATE users SET nom = ?, email = ? WHERE id = ?", (nom, email, id))
            conn.commit()
            flash("Utilisateur mis à jour !", "success")
            return redirect("/")
        except Exception as e:
             flash(f"Erreur lors de la modification : {e}", "error")

    user = conn.execute("SELECT * FROM users WHERE id = ?", (id,)).fetchone()
    if not user:
        flash("Utilisateur introuvable.", "error")
        return redirect("/")
        
    return render_template("edit.html", user=user)

@app.post("/delete/<int:id>")
def delete_user(id):
    conn = get_connection()
    conn.execute("DELETE FROM users WHERE id = ?", (id,))
    conn.commit()
    flash("Utilisateur supprimé.", "success")
    return redirect("/")
    
if __name__ == "__main__":
    app.run(debug=True)
