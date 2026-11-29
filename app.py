
import streamlit as st
import pulp
import numpy as np
import matplotlib.pyplot as plt
from itertools import combinations

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Approche Graphique - PL",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Résolution graphique d'un problème de programmation linéaire")

st.markdown("""
Bienvenue dans notre application de résolution des problèmes
de programmation linéaire à deux variables.

Cette application utilise **PuLP** pour l'optimisation
et **Matplotlib** pour la représentation graphique.
""")

st.divider()

# ==========================================
# FONCTION DE CALCUL DES SOMMETS
# ==========================================

def calculer_sommets(contraintes):

    lignes = [
        (1, 0, 0),
        (0, 1, 0)
    ]

    for a, b, signe, d in contraintes:
        lignes.append((a, b, d))

    sommets = []

    for ligne1, ligne2 in combinations(lignes, 2):

        a1, b1, d1 = ligne1
        a2, b2, d2 = ligne2

        determinant = a1 * b2 - a2 * b1

        if abs(determinant) < 1e-10:
            continue

        x = (d1 * b2 - d2 * b1) / determinant
        y = (a1 * d2 - a2 * d1) / determinant

        if x < -1e-8 or y < -1e-8:
            continue

        valide = True

        for a, b, signe, d in contraintes:

            valeur = a * x + b * y

            if signe == "<=" and valeur > d + 1e-7:
                valide = False

            elif signe == ">=" and valeur < d - 1e-7:
                valide = False

            elif signe == "=" and abs(valeur - d) > 1e-7:
                valide = False

        if valide:

            point = (max(0, x), max(0, y))

            if not any(
                abs(point[0] - p[0]) < 1e-7
                and abs(point[1] - p[1]) < 1e-7
                for p in sommets
            ):
                sommets.append(point)

    return sommets


# ==========================================
# FONCTION DE VERIFICATION
# ==========================================

def verifier_contraintes(x, y, contraintes):

    resultats = []

    for i, (a, b, signe, d) in enumerate(contraintes):

        valeur = a * x + b * y

        if signe == "<=":
            respecte = valeur <= d + 1e-6

        elif signe == ">=":
            respecte = valeur >= d - 1e-6

        else:
            respecte = abs(valeur - d) <= 1e-6

        resultats.append({
            "Contrainte": f"C{i+1}",
            "Valeur calculée": round(valeur, 4),
            "Opérateur": signe,
            "Second membre": d,
            "Respectée": "Oui" if respecte else "Non"
        })

    return resultats


# ==========================================
# 1. FONCTION OBJECTIF
# ==========================================

st.header("🎯 1. Définition de la fonction objectif")

type_optimisation = st.radio(
    "Choisir le type d'optimisation :",
    ["Maximisation", "Minimisation"],
    horizontal=True
)

col1, col2 = st.columns(2)

with col1:
    c1 = st.number_input(
        "Coefficient de x",
        value=3.0,
        key="objectif_x"
    )

with col2:
    c2 = st.number_input(
        "Coefficient de y",
        value=2.0,
        key="objectif_y"
    )

st.info(
    f"Fonction objectif : Z = {c1}x + {c2}y"
)

st.divider()

# ==========================================
# 2. CONTRAINTES
# ==========================================

st.header("📋 2. Saisie des contraintes")

nombre = st.number_input(
    "Nombre de contraintes :",
    min_value=1,
    max_value=8,
    value=3,
    step=1
)

contraintes = []

for i in range(int(nombre)):

    st.subheader(f"Contrainte {i+1}")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        a = st.number_input(
            "Coefficient de x",
            value=float([1, 2, 1, 1, 1, 1, 1, 1][i]),
            key=f"coef_x_{i}"
        )

    with col2:
        b = st.number_input(
            "Coefficient de y",
            value=float([1, 1, 2, 1, 1, 1, 1, 1][i]),
            key=f"coef_y_{i}"
        )

    with col3:
        signe = st.selectbox(
            "Opérateur",
            ["<=", ">=", "="],
            key=f"signe_{i}"
        )

    with col4:
        d = st.number_input(
            "Second membre",
            value=float([4, 6, 6, 5, 5, 5, 5, 5][i]),
            key=f"membre_{i}"
        )

    contraintes.append((a, b, signe, d))

st.caption("Les variables x et y sont supposées positives ou nulles.")

st.divider()

# ==========================================
# 3. PARAMÈTRES DU GRAPHIQUE
# ==========================================

st.header("📐 3. Paramètres du graphique")

limite = st.number_input(
    "Limite des axes :",
    min_value=5,
    max_value=200,
    value=10,
    step=5
)

# ==========================================
# 4. RÉSOLUTION
# ==========================================

st.divider()

if st.button("▶️ RÉSOUDRE LE PROBLÈME", type="primary"):

    if any(a == 0 and b == 0 for a, b, signe, d in contraintes):

        st.error(
            "Chaque contrainte doit avoir au moins "
            "un coefficient non nul."
        )

    else:

        # Création du problème

        if type_optimisation == "Maximisation":

            probleme = pulp.LpProblem(
                "Probleme_PL",
                pulp.LpMaximize
            )

        else:

            probleme = pulp.LpProblem(
                "Probleme_PL",
                pulp.LpMinimize
            )

        # Variables de décision

        x = pulp.LpVariable(
            "x",
            lowBound=0
        )

        y = pulp.LpVariable(
            "y",
            lowBound=0
        )

        # Fonction objectif

        probleme += c1*x + c2*y

        # Ajout des contraintes

        for a, b, signe, d in contraintes:

            expression = a*x + b*y

            if signe == "<=":
                probleme += expression <= d

            elif signe == ">=":
                probleme += expression >= d

            else:
                probleme += expression == d

        # Résolution

        solveur = pulp.PULP_CBC_CMD(msg=False)

        probleme.solve(solveur)

        statut = pulp.LpStatus[probleme.status]

        st.header("📊 4. Résultats de la résolution")

        if statut == "Optimal":

            xv = pulp.value(x)
            yv = pulp.value(y)
            zv = pulp.value(probleme.objective)

            st.success("Solution optimale trouvée !")

            col1, col2, col3 = st.columns(3)

            col1.metric("Valeur de x", f"{xv:.4f}")
            col2.metric("Valeur de y", f"{yv:.4f}")
            col3.metric("Valeur optimale Z", f"{zv:.4f}")

            # ==================================
            # 5. TABLEAU DES SOMMETS
            # ==================================

            st.header("📍 5. Sommets de la région réalisable")

            sommets = calculer_sommets(contraintes)

            if sommets:

                tableau = []

                for i, (xs, ys) in enumerate(sommets):

                    zs = c1*xs + c2*ys

                    tableau.append({
                        "Sommet": chr(65+i),
                        "x": round(xs, 4),
                        "y": round(ys, 4),
                        "Z": round(zs, 4)
                    })

                st.dataframe(
                    tableau,
                    use_container_width=True,
                    hide_index=True
                )

                st.write(
                    f"Nombre de sommets trouvés : {len(sommets)}"
                )

            else:

                st.warning(
                    "Aucun sommet n'a été détecté. "
                    "La région réalisable peut être vide "
                    "ou de dimension inférieure."
                )

            # ==================================
            # 6. GRAPHIQUE
            # ==================================

            st.header("📈 6. Représentation graphique")

            fig, ax = plt.subplots(figsize=(10, 7))

            xx = np.linspace(0, limite, 400)

            # Grille de calcul

            X, Y = np.meshgrid(
                np.linspace(0, limite, 400),
                np.linspace(0, limite, 400)
            )

            zone = np.ones(X.shape, dtype=bool)

            for a, b, signe, d in contraintes:

                expression = a*X + b*Y

                if signe == "<=":
                    zone &= expression <= d + 1e-8

                elif signe == ">=":
                    zone &= expression >= d - 1e-8

                else:
                    zone &= np.abs(expression-d) < 0.02

            # Affichage de la région réalisable

            ax.contourf(
                X,
                Y,
                zone.astype(int),
                levels=[0.5, 1.5],
                colors=["#9BD3AE"],
                alpha=0.55
            )

            # Tracé des contraintes

            couleurs = [
                "blue",
                "red",
                "orange",
                "purple",
                "brown",
                "cyan",
                "magenta",
                "black"
            ]

            for i, (a, b, signe, d) in enumerate(contraintes):

                if b != 0:

                    yy = (d-a*xx)/b

                    ax.plot(
                        xx,
                        yy,
                        color=couleurs[i],
                        linewidth=2,
                        label=f"C{i+1}: {a}x + {b}y {signe} {d}"
                    )

                elif a != 0:

                    ax.axvline(
                        d/a,
                        color=couleurs[i],
                        linewidth=2,
                        label=f"C{i+1}: {a}x {signe} {d}"
                    )

            # Tracé des sommets

            if sommets:

                sx = [p[0] for p in sommets]
                sy = [p[1] for p in sommets]

                ax.scatter(
                    sx,
                    sy,
                    color="blue",
                    s=45,
                    zorder=4,
                    label="Sommets réalisables"
                )

                for i, (xs, ys) in enumerate(sommets):

                    ax.annotate(
                        chr(65+i),
                        (xs, ys),
                        xytext=(5, 7),
                        textcoords="offset points"
                    )

            # Point optimal

            ax.scatter(
                xv,
                yv,
                color="red",
                marker="*",
                s=250,
                zorder=6,
                label="Solution optimale"
            )

            ax.annotate(
                f"({xv:.2f}, {yv:.2f})",
                (xv, yv),
                xytext=(10, 12),
                textcoords="offset points",
                color="red",
                fontweight="bold"
            )

            ax.set_xlim(0, limite)
            ax.set_ylim(0, limite)

            ax.set_xlabel("Variable x")
            ax.set_ylabel("Variable y")

            ax.set_title(
                "Région réalisable et solution optimale"
            )

            ax.grid(alpha=0.3)
            ax.legend(fontsize=8, loc="best")

            st.pyplot(fig)

            plt.close(fig)

            # ==================================
            # 7. VÉRIFICATION DES CONTRAINTES
            # ==================================

            st.header("🔎 7. Vérification des contraintes")

            resultats = verifier_contraintes(
                xv,
                yv,
                contraintes
            )

            st.dataframe(
                resultats,
                use_container_width=True,
                hide_index=True
            )

            # ==================================
            # 8. CONCLUSION
            # ==================================

            st.header("🏆 8. Conclusion")

            st.success(
                f"La solution optimale est x = {xv:.4f}, "
                f"y = {yv:.4f}, avec Z = {zv:.4f}."
            )

            st.write(
                f"Type d'optimisation : {type_optimisation}"
            )

            st.write(
                "Toutes les contraintes sont satisfaites "
                "par la solution obtenue."
            )

        elif statut == "Infeasible":

            st.error(
                "Le problème est irréalisable : "
                "aucune solution ne satisfait toutes les contraintes."
            )

        elif statut == "Unbounded":

            st.warning(
                "Le problème est non borné : "
                "la fonction objectif peut s'améliorer "
                "sans limite dans la région réalisable."
            )

        else:

            st.warning(
                f"Le solveur n'a pas trouvé de solution optimale. "
                f"Statut : {statut}"
            )

# ==========================================
# INFORMATIONS SUR L'APPLICATION
# ==========================================

st.divider()

with st.expander("ℹ️ À propos de l'application"):

    st.write("""
    **Projet : Approche Graphique**

    Cette application permet de résoudre des problèmes
    de programmation linéaire à deux variables.

    Technologies utilisées :

    - Python
    - Streamlit
    - PuLP
    - NumPy
    - Matplotlib

    Méthodes utilisées :

    - Méthode graphique
    - Calcul des intersections des contraintes
    - Détermination des sommets réalisables
    - Optimisation par programmation linéaire
    """)
