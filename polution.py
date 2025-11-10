

import streamlit as st
import pandas as pd
import numpy as np
from matplotlib import pyplot as plt
import seaborn as sns


st.set_page_config(page_title="Qualité de l'Air au Canada", layout="wide")

st.sidebar.title("🌍 Navigation")

uploaded_file = st.sidebar.file_uploader("📂 Charger un fichier CSV (ex: qualite_air.csv)", type=["csv"])

if uploaded_file:
    data = pd.read_csv(uploaded_file)
else:
    fichier = "qualite_air.csv"
    colonnes = [
        'Temperature', 'Humidity', 'PM2.5', 'PM10', 'NO2', 'SO2', 'CO',
        'Proximite_zones_industrielles', 'Densite_population', 'Qualite_air'
    ]
    try:
        data = pd.read_csv(fichier, names=colonnes, header=0)
        lignes = [f"Région {i}" for i in range(1, len(data) + 1)]
        data.index = lignes
    except Exception as e:
        st.error(f"Erreur lors du chargement du fichier : {e}")
        st.stop()


menu = st.sidebar.selectbox(
    "Choisir un volet",
    ["Accueil", "Exploration des données", "Visualisations", "Étude de corrélation", "Conclusions"]
)


if menu == "Accueil":
    st.markdown("""
    <div style='text-align:center'>
        <h1 style='color:green'>Analyse de la Qualité de l'Air au Canada</h1>
        <h3>Projet Streamlit - Automne 2025</h3>
        <p>Ce tableau de bord interactif permet d'analyser les facteurs influençant la pollution atmosphérique
        tels que la température, l'humidité, la densité de population et les concentrations de polluants
        (PM2.5, PM10, NO2, SO2, CO).</p>
        <p>L’objectif est de comprendre comment ces variables interagissent et influencent le niveau de qualité de l’air d’une région donnée.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Jeu de données utilisé")
    st.dataframe(data)

    st.info("""
    *Niveaux de qualité de l’air (variable cible)*  
    - 0 : Bonne 🌿  
    - 1 : Modérée 🌤  
    - 2 : Mauvaise 🌫  
    - 3 : Dangereuse ☠
    """)


elif menu == "Exploration des données":
    st.header("🔍 Exploration des données")

    st.subheader("Aperçu du jeu de données")
    st.dataframe(data.head(10))

    st.subheader("📏 Dimensions du jeu de données")
    st.write(f"{data.shape[0]} lignes et {data.shape[1]} colonnes")

    st.subheader("📊 Types des variables")
    st.write(data.dtypes)

    st.subheader("📉 Valeurs manquantes")
    st.write(data.isnull().sum())

  
    if data.isnull().sum().sum() > 0:
        data = data.fillna(data.median(numeric_only=True))
        st.success("✅ Les valeurs manquantes ont été remplacées par la médiane des colonnes numériques.")
    else:
        st.info("Aucune valeur manquante détectée.")

    st.subheader("📈 Statistiques descriptives")
    st.write(data.describe())

    
    st.subheader("📊 Détails sur les concentrations PM2.5 et PM10")
    for col in ['PM2.5', 'PM10']:
        st.write(f"{col}** → Moyenne: {data[col].mean():.2f}, Médiane: {data[col].median():.2f}, Écart-type: {data[col].std():.2f}")

    
    st.subheader("📦 Quartiles du monoxyde de carbone (CO)")
    st.write(data['CO'].describe()[['25%', '50%', '75%']])

    
    st.subheader("🌡 Distribution des niveaux de qualité de l’air")
    figure, ax = plt.subplots()
    data['Qualite_air'].value_counts().sort_index().plot(
        kind='bar', color=['green', 'yellow', 'orange', 'red'], ax=ax
    )
    ax.set_xlabel("Niveau de qualité (0=Bonne, 1=Modérée, 2=Mauvaise, 3=Dangereuse)")
    ax.set_ylabel("Nombre de régions")
    ax.set_title("Distribution des niveaux de qualité de l’air")
    st.pyplot(figure)


elif menu == "Visualisations":
    st.header("📊 Visualisations des données")

    st.subheader("Histogrammes des variables")
    data.hist(bins=20, figsize=(15, 10), grid=True)
    st.pyplot(plt.gcf())

    st.subheader("Boîtes à moustaches (détection des valeurs aberrantes)")
    data.plot(kind="box", subplots=True, layout=(4, 3), figsize=(15, 12), sharex=False, sharey=False)
    st.pyplot(plt.gcf())

    st.subheader("Lien entre Densité de population et PM2.5")
    fig, ax = plt.subplots()
    sns.scatterplot(
        x="Densite_population", y="PM2.5",
        hue="Qualite_air", data=data, palette="coolwarm", ax=ax
    )
    ax.set_title("Relation entre Densité de population et PM2.5")
    st.pyplot(fig)


elif menu == "Étude de corrélation":
    st.header("📈 Étude de corrélation entre les variables")

    corr = data.corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.heatmap(corr, annot=True, cmap="RdYlGn", fmt=".2f", ax=ax)
    ax.set_title("Matrice de corrélation des variables environnementales")
    st.pyplot(fig)

    st.subheader("🔍 Corrélations avec la qualité de l’air")
    if 'Qualite_air' in data.columns:
        top_corr = corr['Qualite_air'].sort_values(ascending=False)
        st.write(top_corr)
        top3 = top_corr.abs().sort_values(ascending=False)[1:4]
        st.write("🔝 *Trois principaux contributeurs à la pollution :*")
        st.write(top3)

    st.info("""
    💡 *Interprétation suggérée :*
    - Les polluants (PM2.5, PM10, NO2, SO2, CO) sont souvent fortement corrélés positivement avec la pollution.
    - L’humidité et la température peuvent influencer la dispersion des particules.
    - La densité de population et la proximité des zones industrielles sont souvent des indicateurs indirects de pollution accrue.
    """)


elif menu == "Conclusions":
    st.header("🧠 Conclusions et recommandations")

    st.markdown("""
    ### 🧾 Observations principales
    - Les polluants *PM2.5, **PM10* et *NO2* sont les variables les plus corrélées avec la mauvaise qualité de l’air.
    - Une *densité de population élevée* et la *proximité des zones industrielles* augmentent les niveaux de pollution.
    - Les conditions météorologiques (température et humidité) influencent légèrement la dispersion des polluants.

    ### 💬 Recommandations
    - Surveiller les concentrations de *PM2.5* et *PM10* dans les régions densément peuplées.
    - Mettre en place des *zones tampons* autour des zones industrielles.
    - Promouvoir les *transports propres* dans les zones urbaines.
    - Collecter des données sur une période plus longue pour une *analyse temporelle* (évolution annuelle).

    ### 💻 Informations techniques
    - Application développée avec *Python + Streamlit*
    - Bibliothèques : pandas, seaborn, matplotlib, numpy
    - Jeu de données : qualite_air.csv
    """)

    st.success("✅ Fin de l'analyse - Projet complet conforme aux directives !")