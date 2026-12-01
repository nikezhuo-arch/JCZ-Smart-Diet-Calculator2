import math
import streamlit as st

# ============================================================
# JCZ SMART DIET CALCULATOR
# Calcolo indicativo della composizione corporea e del fabbisogno
# ============================================================

st.set_page_config(
    page_title="JCZ Smart Diet Calculator",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------- STILE ---------------------------
st.markdown("""
<style>
    .block-container {max-width: 1180px; padding-top: 1.5rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background: #f5f7fa;
        border: 1px solid #e6eaf0;
        padding: 16px 18px;
        border-radius: 12px;
    }
    .jcz-logo {font-size: 2.25rem; font-weight: 850; letter-spacing: 5px; margin-bottom: -12px;}
    .jcz-sub {color: #6b7280; font-size: 0.95rem; margin-bottom: 1.5rem;}
    .section-title {font-size: 1.15rem; font-weight: 700; margin: 0.4rem 0 0.8rem;}
    .notice {background: #fff7e6; border-left: 4px solid #e6a23c; padding: 12px 15px; border-radius: 7px;}
    .small-note {color: #6b7280; font-size: .85rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="jcz-logo">JCZ</div>', unsafe_allow_html=True)
st.markdown('<div class="jcz-sub">SMART DIET CALCULATOR · Analisi del profilo corporeo e del fabbisogno energetico</div>', unsafe_allow_html=True)

# ---------------------- PROFILO PERSONALE --------------------
st.sidebar.header("PROFILO PERSONALE")
sesso = st.sidebar.selectbox("Sesso", ["Uomo", "Donna"])
eta = st.sidebar.number_input("Età (anni)", min_value=3, max_value=100, value=25, step=1)
altezza = st.sidebar.number_input("Altezza (cm)", min_value=80, max_value=230, value=175, step=1)
peso = st.sidebar.number_input("Peso (kg)", min_value=10.0, max_value=300.0, value=75.0, step=0.5)

st.sidebar.divider()
st.sidebar.subheader("Attività fisica")
attivita = st.sidebar.selectbox(
    "Livello di attività",
    [
        "Sedentario (poco o nessun allenamento)",
        "Leggero (1-3 allenamenti a settimana)",
        "Moderato (3-5 allenamenti a settimana)",
        "Elevato (6-7 allenamenti a settimana)",
        "Molto elevato (lavoro fisico + allenamento)",
    ],
)
fattori = {
    "Sedentario (poco o nessun allenamento)": 1.2,
    "Leggero (1-3 allenamenti a settimana)": 1.375,
    "Moderato (3-5 allenamenti a settimana)": 1.55,
    "Elevato (6-7 allenamenti a settimana)": 1.725,
    "Molto elevato (lavoro fisico + allenamento)": 1.9,
}

obiettivo = st.sidebar.selectbox(
    "Obiettivo",
    ["Mantenimento", "Dimagrimento", "Aumento di peso"],
)

# -------------------- COMPOSIZIONE CORPOREA ------------------
st.sidebar.divider()
st.sidebar.subheader("Composizione corporea")
metodo_grasso = st.sidebar.radio(
    "Come vuoi inserire la massa grassa?",
    ["Stima tramite circonferenze", "Inserisco la percentuale già nota"],
)

percentuale_grasso = None
if metodo_grasso == "Inserisco la percentuale già nota":
    percentuale_grasso = st.sidebar.number_input(
        "Massa grassa (%)", min_value=2.0, max_value=70.0, value=20.0, step=0.5
    )
else:
    st.sidebar.caption("Misure in centimetri, prese con un metro da sarta.")
    collo = st.sidebar.number_input("Circonferenza collo (cm)", min_value=15.0, max_value=80.0, value=38.0, step=0.5)
    vita = st.sidebar.number_input("Circonferenza vita (cm)", min_value=35.0, max_value=200.0, value=85.0, step=0.5)
    if sesso == "Donna":
        fianchi = st.sidebar.number_input("Circonferenza fianchi (cm)", min_value=40.0, max_value=200.0, value=100.0, step=0.5)
    else:
        fianchi = None

    # Formula US Navy in unità metriche. È una stima, non una misurazione clinica.
    if sesso == "Uomo":
        if vita > collo:
            percentuale_grasso = (
                495 / (1.0324 - 0.19077 * math.log10(vita - collo)
                       + 0.15456 * math.log10(altezza)) - 450
            )
    else:
        if vita + fianchi > collo:
            percentuale_grasso = (
                495 / (1.29579 - 0.35004 * math.log10(vita + fianchi - collo)
                       + 0.22100 * math.log10(altezza)) - 450
            )

if percentuale_grasso is not None:
    percentuale_grasso = max(2.0, min(70.0, percentuale_grasso))

# ------------------------ FUNZIONI ----------------------------
def bmi_category(bmi):
    if bmi < 18.5:
        return "Sottopeso"
    if bmi < 25:
        return "Normopeso"
    if bmi < 30:
        return "Sovrappeso"
    return "Obesità"

def body_fat_range(sex, age):
    # Intervalli orientativi semplificati per adulti; non diagnostici.
    if sex == "Uomo":
        if age < 40:
            return 8, 20
        elif age < 60:
            return 11, 22
        return 13, 25
    else:
        if age < 40:
            return 21, 33
        elif age < 60:
            return 23, 34
        return 24, 36

# ------------------------- RISULTATI --------------------------
st.markdown("## Risultati del profilo")

if eta < 18:
    st.warning(
        "Questa versione è progettata per il calcolo degli adulti. "
        "Per chi ha meno di 18 anni non vengono applicati BMI adulti, "
        "formule caloriche o obiettivi di dimagrimento/aumento: la valutazione "
        "deve usare curve di crescita specifiche per età e sesso ed essere "
        "seguita da un pediatra o dietista pediatrico."
    )
    st.info("Puoi visualizzare i dati inseriti, ma i risultati nutrizionali per adulti sono disattivati.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Età", f"{eta} anni")
    c2.metric("Altezza", f"{altezza} cm")
    c3.metric("Peso", f"{peso:.1f} kg")
    st.stop()

bmi = peso / ((altezza / 100) ** 2)
mb = 10 * peso + 6.25 * altezza - 5 * eta + (5 if sesso == "Uomo" else -161)
tdee = mb * fattori[attivita]

if obiettivo == "Dimagrimento":
    calorie_obiettivo = tdee * 0.85
elif obiettivo == "Aumento di peso":
    calorie_obiettivo = tdee * 1.10
else:
    calorie_obiettivo = tdee

calorie_obiettivo = max(1200, calorie_obiettivo)
categoria_bmi = bmi_category(bmi)

massa_grassa_kg = peso * percentuale_grasso / 100 if percentuale_grasso is not None else None
massa_magra_kg = peso - massa_grassa_kg if massa_grassa_kg is not None else None

# Macro indicativi per adulti: non sono prescrizioni individuali.
proteine_g = peso * 1.6
grassi_g = (calorie_obiettivo * 0.25) / 9
carboidrati_g = max(0, (calorie_obiettivo - proteine_g * 4 - grassi_g * 9) / 4)
fibre_g = calorie_obiettivo * 14 / 1000

# Riga principale delle metriche
m1, m2, m3, m4 = st.columns(4)
m1.metric("BMI", f"{bmi:.1f}", categoria_bmi)
m2.metric("Metabolismo basale", f"{mb:.0f} kcal")
m3.metric("Fabbisogno giornaliero", f"{tdee:.0f} kcal")
m4.metric("Obiettivo calorico", f"{calorie_obiettivo:.0f} kcal")

st.divider()
st.markdown("### Composizione corporea")
if percentuale_grasso is None:
    st.info("Inserisci misure valide per calcolare la stima della massa grassa.")
else:
    bf_min, bf_max = body_fat_range(sesso, eta)
    b1, b2, b3, b4 = st.columns(4)
    b1.metric("Massa grassa", f"{percentuale_grasso:.1f}%")
    b2.metric("Massa grassa (kg)", f"{massa_grassa_kg:.1f} kg")
    b3.metric("Massa magra", f"{massa_magra_kg:.1f} kg")
    b4.metric("Massa magra (%)", f"{100-percentuale_grasso:.1f}%")

    if percentuale_grasso < bf_min:
        bf_text = "inferiore all'intervallo orientativo"
    elif percentuale_grasso <= bf_max:
        bf_text = "nell'intervallo orientativo"
    else:
        bf_text = "superiore all'intervallo orientativo"
    st.caption(
        f"Per sesso ed età selezionati, il riferimento orientativo usato è "
        f"{bf_min}-{bf_max}%. La stima è influenzata dalla precisione delle "
        f"circonferenze e non equivale a una misurazione clinica."
    )

st.divider()
st.markdown("### Valutazione complessiva")

if percentuale_grasso is not None:
    bf_min, bf_max = body_fat_range(sesso, eta)
    if bmi >= 25 and percentuale_grasso <= bf_max:
        profilo = "Possibile corporatura muscolosa o robusta"
        descrizione = (
            "Il BMI è sopra il normopeso, ma la percentuale di massa grassa "
            "non risulta elevata rispetto al riferimento orientativo. "
            "La massa muscolare può contribuire al peso: valuta anche "
            "circonferenza vita, andamento nel tempo e altri indicatori."
        )
    elif bmi < 18.5 and percentuale_grasso < bf_min:
        profilo = "Corporatura molto esile"
        descrizione = "BMI e stima della massa grassa sono entrambi bassi rispetto ai riferimenti orientativi."
    elif bmi < 25 and percentuale_grasso <= bf_max:
        profilo = "Corporatura nella fascia di riferimento"
        descrizione = "BMI e stima della massa grassa sono compatibili con gli intervalli orientativi utilizzati."
    elif percentuale_grasso > bf_max:
        profilo = "Percentuale di massa grassa elevata"
        descrizione = "La stima della massa grassa supera l'intervallo orientativo. Considera anche circonferenza vita e valutazione professionale."
    else:
        profilo = "Profilo da approfondire"
        descrizione = "I due indicatori non forniscono da soli un quadro completo della composizione corporea."

    st.subheader(profilo)
    st.write(descrizione)
else:
    st.write(
        f"Il BMI è {categoria_bmi.lower()}. Il BMI non distingue massa muscolare "
        "e massa grassa: inserisci una percentuale di grasso o le circonferenze "
        "per ottenere un quadro più completo."
    )

st.divider()
st.markdown("### Fabbisogno e macronutrienti")
st.caption("Valori matematici indicativi per adulti sani: non costituiscono una dieta o una prescrizione medica.")
n1, n2, n3, n4 = st.columns(4)
n1.metric("Proteine", f"{proteine_g:.0f} g/die")
n2.metric("Carboidrati", f"{carboidrati_g:.0f} g/die")
n3.metric("Grassi", f"{grassi_g:.0f} g/die")
n4.metric("Fibre", f"{fibre_g:.0f} g/die")

with st.expander("Come vengono calcolati i risultati"):
    st.markdown("""
    - **BMI:** peso (kg) / altezza² (m).
    - **Metabolismo basale:** formula Mifflin-St Jeor.
    - **Fabbisogno giornaliero:** metabolismo basale × fattore di attività.
    - **Obiettivo calorico:** mantenimento, oppure variazione indicativa del 15% (dimagrimento) o 10% (aumento).
    - **Massa grassa:** percentuale inserita oppure stima tramite formula US Navy basata sulle circonferenze.
    - **Macronutrienti:** proteine stimate a 1,6 g/kg; grassi al 25% delle calorie; carboidrati per differenza; fibre 14 g ogni 1.000 kcal.
    """)

st.markdown("---")
st.markdown(
    '<div class="small-note">JCZ Smart Diet Calculator · Strumento informativo. '
    'Le formule sono stime e possono non essere adatte a gravidanza, patologie, '
    'disturbi alimentari, atleti agonisti o situazioni cliniche particolari. '
    'Per decisioni nutrizionali personalizzate rivolgiti a un professionista qualificato.</div>',
    unsafe_allow_html=True,
)
