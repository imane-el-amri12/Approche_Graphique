import streamlit as st
import pulp
import numpy as np
import matplotlib.pyplot as plt

# Titre de l'application
st.title("Résolution graphique d'un problème de PL")
st.write("Résoudre un problème de programmation linéaire à deux variables.")

# Choix du type d'optimisation
type_opt = st.selectbox(
    "Type d'optimisation",
    ["Maximisation", "Minimisation"]
)

# Saisie de la fonction objectif
st.header("1. Fonction objectif")

c1 = st.number_input("Coefficient de x", value=3.0)
c2 = st.number_input("Coefficient de y", value=2.0)

st.write(f"Fonction objectif : Z = {c1}x + {c2}y")

# Saisie des contraintes
st.header("2. Contraintes")

contraintes = []

for i in range(3):
    st.subheader(f"Contrainte {i+1}")

    col1, col2, col3 = st.columns(3)

    with col1:
        a = st.number_input(
            f"Coefficient de x",
            value=float([1, 2, 1][i]),
            key=f"a{i}"
        )

    with col2:
        b = st.number_input(
            f"Coefficient de y",
            value=float([1, 1, 2][i]),
            key=f"b{i}"
        )

    with col3:
        d = st.number_input(
            f"Second membre",
            value=float([4, 6, 6][i]),
            key=f"d{i}"
        )

    contraintes.append((a, b, d))

# Domaine de recherche du graphique
limite = st.number_input(
    "Limite des axes du graphique",
    min_value=5,
    max_value=100,
    value=10
)

# Bouton de résolution
if st.button("Résoudre le problème"):

    # Création du problème
    if type_opt == "Maximisation":
        probleme = pulp.LpProblem(
            "Probleme_PL",
            pulp.LpMaximize
        )
    else:
        probleme = pulp.LpProblem(
            "Probleme_PL",
            pulp.LpMinimize
        )

    # Variables positives
    x = pulp.LpVariable("x", lowBound=0)
    y = pulp.LpVariable("y", lowBound=0)

    # Fonction objectif
    probleme += c1*x + c2*y

    # Ajout des contraintes
    for a, b, d in contraintes:
        probleme += a*x + b*y <= d

    # Résolution avec PuLP
    probleme.solve(pulp.PULP_CBC_CMD(msg=False))

    statut = pulp.LpStatus[probleme.status]

    st.header("3. Résultats")

    st.write("Statut :", statut)

    if statut == "Optimal":

        xv = pulp.value(x)
        yv = pulp.value(y)
        zv = pulp.value(probleme.objective)

        st.success("Solution optimale trouvée !")

        st.write(f"Valeur optimale de x : {xv:.4f}")
        st.write(f"Valeur optimale de y : {yv:.4f}")
        st.write(f"Valeur optimale de Z : {zv:.4f}")

        # Préparation du graphique
        X, Y = np.meshgrid(
            np.linspace(0, limite, 300),
            np.linspace(0, limite, 300)
        )

        zone = np.ones(X.shape, dtype=bool)

        for a, b, d in contraintes:
            zone &= (a*X + b*Y <= d + 1e-9)

        # Tracé du graphique
        fig, ax = plt.subplots(figsize=(8, 6))

        ax.contourf(
            X, Y, zone.astype(int),
            levels=[0.5, 1.5],
            alpha=0.3
        )

        couleurs = ["blue", "green", "orange"]

        for i, (a, b, d) in enumerate(contraintes):

            if b != 0:
                xx = np.linspace(0, limite, 300)
                yy = (d - a*xx) / b

                ax.plot(
                    xx, yy,
                    label=f"Contrainte {i+1}",
                    color=couleurs[i]
                )

            elif a != 0:
                ax.axvline(
                    d/a,
                    label=f"Contrainte {i+1}",
                    color=couleurs[i]
                )

        # Point optimal
        ax.scatter(
            xv, yv,
            color="red",
            s=100,
            label="Solution optimale"
        )

        ax.set_xlim(0, limite)
        ax.set_ylim(0, limite)
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_title("Représentation graphique")
        ax.grid()
        ax.legend()

        st.pyplot(fig)

    else:
        st.error("Aucune solution optimale finie n'a été trouvée.")

# --- Code de vérification de syntaxe ---
import py_compile
try:
    py_compile.compile("app.py", doraise=True)
    print("Le fichier app.py a été généré et ne contient pas d'erreur de syntaxe.")
except Exception as e:
    print(f"Erreur de syntaxe détectée : {e}")
