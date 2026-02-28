import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 1. Configuration de la page
st.set_page_config(page_title="Dashboard JEANBRUN", page_icon="🏢", layout="wide")

st.title("📊 Dashboard Conseiller - Projection JEANBRUN")
st.markdown("---")

# 2. Chargement des données Excel
@st.cache_data
def load_data():
    # On charge l'onglet Moteur (en ignorant les 2 premières lignes de titre)
    file_path = "Simulation_JEANBRUN_V8.xlsx"
    df = pd.read_excel(file_path, sheet_name="Moteur", skiprows=2)
    
    # Nettoyage des colonnes (enlever les retours à la ligne)
    df.columns = df.columns.str.replace('\n', ' ')
    
    # On garde uniquement les lignes avec des numéros d'années valides
    df = df[pd.to_numeric(df['Année'], errors='coerce').notnull()]
    df['Année'] = df['Année'].astype(int)
    
    return df

try:
    df = load_data()
    
    # 3. KPI Principaux (En-tête)
    col1, col2, col3, col4 = st.columns(4)
    
    # On récupère les valeurs clés
    eco_total = df["Économie fiscale"].sum()
    effort_moyen = df["Effort d'épargne moyen "].iloc[0] # Modifie le nom exact selon ton excel
    enrichissement_15 = df.loc[df['Année'] == 15, "Enrichis. patrimoine net PV"].values[0]
    tri_25 = df.loc[df['Année'] == 25, "TRI investisseur (si revente)"].values[0]

    with col1:
        st.metric(label="💰 Économie Fiscale Totale", value=f"{eco_total:,.0f} €".replace(',', ' '))
    with col2:
        st.metric(label="📉 Effort d'Épargne Moyen", value=f"{effort_moyen:,.0f} € / mois".replace(',', ' '))
    with col3:
        st.metric(label="📈 Enrichissement (15 ans)", value=f"{enrichissement_15:,.0f} €".replace(',', ' '))
    with col4:
        st.metric(label="🎯 TRI Investisseur (25 ans)", value=f"{tri_25*100:.2f} %")

    st.markdown("---")

    # 4. Graphiques Interactifs
    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        st.subheader("Comparaison de la Fiscalité (IR + PS)")
        fig_impot = go.Figure()
        fig_impot.add_trace(go.Bar(x=df['Année'], y=df['Total avant'], name="Impôt Avant", marker_color='#e74c3c'))
        fig_impot.add_trace(go.Bar(x=df['Année'], y=df['Total après'], name="Impôt Après", marker_color='#2ecc71'))
        fig_impot.update_layout(barmode='group', xaxis_title="Année", yaxis_title="Montant (€)", hovermode="x unified")
        st.plotly_chart(fig_impot, use_container_width=True)

    with row1_col2:
        st.subheader("Économie d'Impôt Annuelle")
        fig_eco = px.area(df, x='Année', y='Économie fiscale', markers=True, color_discrete_sequence=['#3498db'])
        fig_eco.update_layout(xaxis_title="Année", yaxis_title="Économie (€)", hovermode="x unified")
        st.plotly_chart(fig_eco, use_container_width=True)

    row2_col1, row2_col2 = st.columns(2)

    with row2_col1:
        st.subheader("Création de Patrimoine")
        fig_pat = go.Figure()
        fig_pat.add_trace(go.Scatter(x=df['Année'], y=df['Valeur bien'], name="Valeur du Bien", line=dict(color='#9b59b6', width=3)))
        fig_pat.add_trace(go.Scatter(x=df['Année'], y=df['CRD fin année'], name="Capital Restant Dû", line=dict(color='#e67e22', width=3)))
        fig_pat.update_layout(xaxis_title="Année", yaxis_title="Montant (€)", hovermode="x unified")
        st.plotly_chart(fig_pat, use_container_width=True)

    with row2_col2:
        st.subheader("Effort d'Épargne Mensuel")
        # Couleurs : Vert si positif (cash flow positif), Rouge si négatif (effort)
        df['Couleur_Effort'] = df["Effort d'epargne MENSUEL (hors apport)"].apply(lambda x: '#e74c3c' if x < 0 else '#2ecc71')
        fig_effort = go.Figure()
        fig_effort.add_trace(go.Bar(x=df['Année'], y=df["Effort d'epargne MENSUEL (hors apport)"], marker_color=df['Couleur_Effort'], name="Effort Mensuel"))
        fig_effort.update_layout(xaxis_title="Année", yaxis_title="€ / mois", hovermode="x")
        st.plotly_chart(fig_effort, use_container_width=True)

except Exception as e:
    st.error(f"Erreur lors du chargement des données. Vérifiez que le fichier Excel est présent et bien formaté. Détail : {e}")