
import streamlit as st
import pulp
import numpy as np
import matplotlib.pyplot as plt


# Fonction pour calculer les sommets (2 variables uniquement)
def calculer_sommets(contraintes):

    lignes = [(1, 0, 0), (0, 1, 0)]

    for a, b, signe, d in contraintes:
        if a != 0 or b != 0:
            lignes.append((a, b, d))

    sommets = []

    for i in range(len(lignes)):
        for j in range(i + 1, len(lignes)):

            a1, b1, d1 = lignes[i]
            a2, b2, d2 = lignes[j]

            determinant = a1 * b2 - a2 * b1

            if abs(determinant) > 1e-9:

                xs = (d1 * b2 - d2 * b1) / determinant
                ys = (a1 * d2 - a2 * d1) / determinant

                if xs >= -1e-9 and ys >= -1e-9:

                    valide = True

                    for a, b, signe, d in contraintes:

                        valeur = a * xs + b * ys

                        if signe == "<=" and valeur > d + 1e-9:
                            valide = False

                        elif signe == ">=" and valeur < d - 1e-9:
                            valide = False

                        elif signe == "=" and abs(valeur - d) > 1e-9:
                            valide = False

                    if valide:
                        sommets.append((max(0, xs), max(0, ys)))

    sommets_uniques = []

    for point in sommets:

        existe = False

        for autre in sommets_uniques:

            if (abs(point[0] - autre[0]) < 1e-7
                    and abs(point[1] - autre[1]) < 1e-7):
                existe = True
                break

        if not existe:
            sommets_uniques.append(point)

    return sommets_uniques


# Configuration de la page
st.set_page_config(
    page_title="Approche Graphique",
    layout="wide"
)

st.title("Résolution d'un problème de programmation linéaire")
st.write("Application de résolution des problèmes de PL.")


# 1. Fonction objectif
st.header("1. Fonction objectif")

type_opt = st.selectbox(
    "Type d'optimisation",
    ["Maximisation", "Minimisation"]
)

# Choix du nombre de variables
nb_variables = st.number_input(
    "Nombre de variables",
    min_value=2,
    max_value=8,
    value=2,
    step=1
)

# Noms des variables
noms_variables = ["x", "y", "z", "w", "u", "v", "t", "p"]

variables = noms_variables[:int(nb_variables)]

# Saisie des coefficients de la fonction objectif
coefficients = []

st.subheader("Coefficients de la fonction objectif")

colonnes = st.columns(int(nb_variables))

for i in range(int(nb_variables)):

    with colonnes[i]:

        coefficient = st.number_input(
            f"Coefficient de {variables[i]}",
            value=float([3, 2, 5, 1, 1, 1, 1, 1][i]),
            key=f"objectif_{i}"
        )

        coefficients.append(coefficient)

# Affichage de la fonction objectif
termes = []

for i in range(int(nb_variables)):
    termes.append(f"({coefficients[i]}){variables[i]}")

st.write("**Fonction objectif :**")
st.latex("Z = " + " + ".join(termes))


# 2. Contraintes
st.header("2. Contraintes")

n = st.number_input(
    "Nombre de contraintes",
    min_value=1,
    max_value=8,
    value=3,
    step=1
)

contraintes = []

for i in range(int(n)):

    st.subheader(f"Contrainte {i + 1}")

    colonnes = st.columns(int(nb_variables) + 2)

    coeffs_contrainte = []

    # Saisie des coefficients
    for j in range(int(nb_variables)):

        with colonnes[j]:

            a = st.number_input(
                f"Coeff. {variables[j]}",
                value=float([1, 1, 2, 1, 1, 1, 1, 1][j]),
                key=f"contrainte_{i}_{j}"
            )

            coeffs_contrainte.append(a)

    # Signe de la contrainte
    with colonnes[int(nb_variables)]:

        signe = st.selectbox(
            "Signe",
            ["<=", ">=", "="],
            key=f"signe_{i}"
        )

    # Second membre
    with colonnes[int(nb_variables) + 1]:

        d = st.number_input(
            "Second membre",
            value=float([4, 6, 6, 5, 5, 5, 5, 5][i]),
            key=f"second_membre_{i}"
        )

    contraintes.append((coeffs_contrainte, signe, d))


# 3. Résolution
st.header("3. Résolution")

if st.button("Résoudre le problème"):

    # Vérification des contraintes
    if all(all(a == 0 for a in coeffs)
           for coeffs, signe, d in contraintes):

        st.error(
            "Chaque contrainte doit avoir au moins un coefficient non nul."
        )

    else:

        # Création du problème
        if type_opt == "Maximisation":
            prob = pulp.LpProblem("PL", pulp.LpMaximize)
        else:
            prob = pulp.LpProblem("PL", pulp.LpMinimize)

        # Création des variables de décision
        variables_pulp = {}

        for nom in variables:

            variables_pulp[nom] = pulp.LpVariable(
                nom,
                lowBound=0
            )

        # Fonction objectif
        expression_objectif = pulp.lpSum(
            coefficients[i] * variables_pulp[variables[i]]
            for i in range(int(nb_variables))
        )

        prob += expression_objectif

        # Ajout des contraintes
        for coeffs, signe, d in contraintes:

            expression = pulp.lpSum(
                coeffs[j] * variables_pulp[variables[j]]
                for j in range(int(nb_variables))
            )

            if signe == "<=":
                prob += expression <= d

            elif signe == ">=":
                prob += expression >= d

            else:
                prob += expression == d

        # Résolution
        prob.solve(pulp.PULP_CBC_CMD(msg=False))

        statut = pulp.LpStatus[prob.status]

        st.subheader("Résultats")
        st.write("Statut :", statut)

        if statut == "Optimal":

            # Récupération des valeurs optimales
            valeurs_optimales = {}

            for nom in variables:

                valeurs_optimales[nom] = pulp.value(
                    variables_pulp[nom]
                )

            valeur_z = pulp.value(prob.objective)

            # Affichage des résultats
            st.subheader("Solution optimale")

            colonnes = st.columns(int(nb_variables) + 1)

            for i, nom in enumerate(variables):

                colonnes[i].metric(
                    f"Valeur de {nom}",
                    f"{valeurs_optimales[nom]:.4f}"
                )

            colonnes[int(nb_variables)].metric(
                "Valeur optimale Z",
                f"{valeur_z:.4f}"
            )

            # Vérification des contraintes
            st.header("4. Vérification des contraintes")

            for i, (coeffs, signe, d) in enumerate(contraintes):

                gauche = sum(
                    coeffs[j] * valeurs_optimales[variables[j]]
                    for j in range(int(nb_variables))
                )

                st.write(
                    f"Contrainte {i + 1} : "
                    f"{gauche:.4f} {signe} {d:.4f}"
                )

            # Graphique et sommets pour deux variables
            if int(nb_variables) == 2:

                st.header("5. Sommets de la région réalisable")

                # Conversion au format utilisé par calculer_sommets
                contraintes_2d = []

                for coeffs, signe, d in contraintes:

                    contraintes_2d.append(
                        (coeffs[0], coeffs[1], signe, d)
                    )

                sommets = calculer_sommets(contraintes_2d)

                if sommets:

                    tableau = []

                    for xs, ys in sommets:

                        z = coefficients[0] * xs + coefficients[1] * ys

                        tableau.append({
                            "x": round(xs, 4),
                            "y": round(ys, 4),
                            "Z": round(z, 4)
                        })

                    st.dataframe(
                        tableau,
                        use_container_width=True
                    )

                else:
                    st.warning("Aucun sommet réalisable trouvé.")

                # Représentation graphique
                st.header("6. Représentation graphique")

                valeurs = [
                    valeurs_optimales["x"],
                    valeurs_optimales["y"]
                ]

                for xs, ys in sommets:
                    valeurs.extend([xs, ys])

                limite = max(10, 1.5 * max(valeurs))

                X, Y = np.meshgrid(
                    np.linspace(0, limite, 300),
                    np.linspace(0, limite, 300)
                )

                # Région réalisable
                zone = (X >= 0) & (Y >= 0)

                for a, b, signe, d in contraintes_2d:

                    expression = a * X + b * Y

                    if signe == "<=":
                        zone &= expression <= d + 1e-9

                    elif signe == ">=":
                        zone &= expression >= d - 1e-9

                    else:
                        zone &= np.abs(expression - d) < 0.03

                # Création du graphique
                fig, ax = plt.subplots(figsize=(9, 6))

                if any(signe != "="
                       for coeffs, signe, d in contraintes):

                    ax.contourf(
                        X,
                        Y,
                        zone.astype(int),
                        levels=[0.5, 1.5],
                        alpha=0.3
                    )

                couleurs = [
                    "blue", "green", "orange", "purple",
                    "brown", "cyan", "magenta", "gray"
                ]

                xx = np.linspace(0, limite, 300)

                # Tracé des contraintes
                for i, (a, b, signe, d) in enumerate(contraintes_2d):

                    if b != 0:

                        yy = (d - a * xx) / b

                        ax.plot(
                            xx,
                            yy,
                            color=couleurs[i],
                            label=f"Contrainte {i + 1}"
                        )

                    elif a != 0:

                        ax.axvline(
                            d / a,
                            color=couleurs[i],
                            label=f"Contrainte {i + 1}"
                        )

                # Affichage des sommets
                for xs, ys in sommets:

                    ax.scatter(xs, ys, color="green", s=40)

                    ax.annotate(
                        f"({xs:.2f}, {ys:.2f})",
                        (xs, ys),
                        xytext=(5, 5),
                        textcoords="offset points"
                    )

                # Solution optimale
                xv = valeurs_optimales["x"]
                yv = valeurs_optimales["y"]

                ax.scatter(
                    xv,
                    yv,
                    color="red",
                    s=100,
                    label="Solution optimale",
                    zorder=5
                )

                ax.set_xlim(0, limite)
                ax.set_ylim(0, limite)
                ax.set_xlabel("x")
                ax.set_ylabel("y")
                ax.set_title(
                    "Région réalisable et solution optimale"
                )
                ax.grid()
                ax.legend()

                st.pyplot(fig)

            else:

                st.info(
                    "Le graphique et le calcul des sommets sont "
                    "disponibles uniquement pour deux variables. "
                    "La résolution numérique fonctionne avec "
                    "plusieurs variables."
                )

        else:

            st.warning(
                "Le problème ne possède pas de solution optimale finie. "
                "Vérifiez les contraintes."
            )

    
