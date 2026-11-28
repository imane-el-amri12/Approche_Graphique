
import streamlit as st
import pulp
import numpy as np
import matplotlib.pyplot as plt


# Fonction pour calculer les sommets de la région réalisable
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

st.title("Résolution graphique d'un problème de programmation linéaire")
st.write("Application de résolution des problèmes PL à deux variables.")


# 1. Fonction objectif
st.header("1. Fonction objectif")

type_opt = st.selectbox(
    "Type d'optimisation",
    ["Maximisation", "Minimisation"]
)

col1, col2 = st.columns(2)

with col1:
    c1 = st.number_input("Coefficient de x", value=3.0)

with col2:
    c2 = st.number_input("Coefficient de y", value=2.0)

st.write(f"Z = {c1}x + {c2}y")


# 2. Nombre de contraintes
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

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        a = st.number_input(
            "Coefficient x",
            value=float([1, 2, 1][i] if i < 3 else 1),
            key=f"a{i}"
        )

    with col2:
        b = st.number_input(
            "Coefficient y",
            value=float([1, 1, 2][i] if i < 3 else 1),
            key=f"b{i}"
        )

    with col3:
        signe = st.selectbox(
            "Signe",
            ["<=", ">=", "="],
            key=f"s{i}"
        )

    with col4:
        d = st.number_input(
            "Second membre",
            value=float([4, 6, 6][i] if i < 3 else 5),
            key=f"d{i}"
        )

    contraintes.append((a, b, signe, d))


# 3. Résolution
st.header("3. Résolution")

if st.button("Résoudre le problème"):

    # Vérification des coefficients
    if all(a == 0 and b == 0 for a, b, signe, d in contraintes):

        st.error(
            "Chaque contrainte doit avoir au moins un coefficient non nul."
        )

    else:

        # Création du problème
        if type_opt == "Maximisation":
            prob = pulp.LpProblem("PL", pulp.LpMaximize)
        else:
            prob = pulp.LpProblem("PL", pulp.LpMinimize)

        # Variables de décision
        x = pulp.LpVariable("x", lowBound=0)
        y = pulp.LpVariable("y", lowBound=0)

        # Fonction objectif
        prob += c1 * x + c2 * y

        # Ajout des contraintes
        for a, b, signe, d in contraintes:

            expression = a * x + b * y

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

            xv = pulp.value(x)
            yv = pulp.value(y)
            zv = pulp.value(prob.objective)

            # Affichage de la solution optimale
            col1, col2, col3 = st.columns(3)

            col1.metric("Valeur de x", f"{xv:.4f}")
            col2.metric("Valeur de y", f"{yv:.4f}")
            col3.metric("Valeur optimale Z", f"{zv:.4f}")

            # 4. Calcul des sommets
            st.header("4. Sommets de la région réalisable")

            sommets = calculer_sommets(contraintes)

            if sommets:

                tableau = []

                for xs, ys in sommets:

                    z = c1 * xs + c2 * ys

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

            # 5. Représentation graphique
            st.header("5. Représentation graphique")

            # Détermination des limites du graphique
            valeurs = [xv, yv]

            for xs, ys in sommets:
                valeurs.extend([xs, ys])

            limite = max(10, 1.5 * max(valeurs))

            X, Y = np.meshgrid(
                np.linspace(0, limite, 300),
                np.linspace(0, limite, 300)
            )

            # Détermination de la région réalisable
            zone = (X >= 0) & (Y >= 0)

            for a, b, signe, d in contraintes:

                expression = a * X + b * Y

                if signe == "<=":
                    zone &= expression <= d + 1e-9

                elif signe == ">=":
                    zone &= expression >= d - 1e-9

                else:
                    zone &= np.abs(expression - d) < 0.03

            # Création du graphique
            fig, ax = plt.subplots(figsize=(9, 6))

            if any(signe != "=" for a, b, signe, d in contraintes):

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
            for i, (a, b, signe, d) in enumerate(contraintes):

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
            ax.set_title("Région réalisable et solution optimale")
            ax.grid()
            ax.legend()

            st.pyplot(fig)

            # 6. Vérification des contraintes
            st.header("6. Vérification des contraintes")

            for i, (a, b, signe, d) in enumerate(contraintes):

                gauche = a * xv + b * yv

                st.write(
                    f"Contrainte {i + 1} : "
                    f"{gauche:.4f} {signe} {d:.4f}"
                )

        else:

            st.warning(
                "Le problème ne possède pas de solution optimale finie. "
                "Vérifiez les contraintes."
            )
