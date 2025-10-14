import streamlit as st
import pandas as pd
import re
from collections import Counter

# Cargar dataset
try:
    df = pd.read_csv("data/ejercicios_algebra.csv")
except FileNotFoundError:
    st.error("❌ No se encontró el archivo 'ejercicios_algebra_ampliado.csv' en la carpeta 'data/'.")
    st.stop()

st.title("Tutor Inteligente de Álgebra 🧠📘")

# Inicializar variables
if 'aciertos' not in st.session_state:
    st.session_state.aciertos = 0
if 'errores' not in st.session_state:
    st.session_state.errores = 0
if 'historial' not in st.session_state:
    st.session_state.historial = []

# Selector de tema
temas = df["tema"].unique()
tema_seleccionado = st.selectbox("Selecciona un tema:", ["Todos"] + list(temas))
df_filtrado = df if tema_seleccionado == "Todos" else df[df["tema"] == tema_seleccionado]

# Teoría
teoria = {
    "Ecuaciones Lineales": "Una ecuación lineal tiene una variable a la potencia 1. Se resuelve despejando.",
    "Productos Notables": "Son patrones como (a + b)^2 = a^2 + 2ab + b^2.",
    "Simplificación": "Se trata de reducir una expresión combinando términos semejantes.",
    "Factorización": "Es reescribir una expresión como producto de factores.",
    "Multiplicación de Polinomios": "Usamos la propiedad distributiva para multiplicar término a término.",
    "División Algebraica": "Dividimos cada término del numerador por el denominador si es posible.",
    "Valor Numérico": "Sustituimos las variables por números dados.",
    "Identidades Algebraicas": "Igualdades que se cumplen para cualquier valor de las variables.",
    "Inecuaciones": "Se resuelven como ecuaciones, pero manteniendo el sentido de la desigualdad.",
    "Sistemas de Ecuaciones": "Conjunto de ecuaciones que deben cumplirse al mismo tiempo."
}

# Función para limpiar texto
def normalizar(texto):
    texto = texto.strip().lower()
    texto = re.sub(r"\s+", "", texto)
    return texto

# Seleccionar ejercicio actual
if 'ejercicio_actual' not in st.session_state or st.session_state.tema_actual != tema_seleccionado:
    st.session_state.ejercicio_actual = df_filtrado.sample(1).iloc[0]
    st.session_state.tema_actual = tema_seleccionado

ejercicio = st.session_state.ejercicio_actual
st.markdown(f"### Tema: {ejercicio['tema']}")
st.subheader("Ejercicio:")
st.write(ejercicio['enunciado'])

# Botón de ayuda
if st.button("¿Necesitas ayuda con este tema?"):
    st.info(teoria.get(ejercicio['tema'], "Pronto añadiremos teoría para este tema."))

# Entrada
respuesta_usuario = st.text_input("Tu respuesta:")

# Evaluación
if st.button("Evaluar respuesta"):
    r_usuario = normalizar(respuesta_usuario)
    r_correcta = normalizar(ejercicio['respuesta'])
    correcta = False
    mensaje = ""

    try:
        if float(r_usuario.replace("x=", "")) == float(re.findall(r"[-+]?\d*\.?\d+", r_correcta)[0]):
            correcta = True
            mensaje = "✅ ¡Correcto! Buen trabajo."
    except:
        pass

    if not correcta:
        if r_usuario == r_correcta:
            correcta = True
            mensaje = "✅ ¡Muy bien! Tu respuesta es correcta."
        elif r_usuario.replace("x=", "") == r_correcta.replace("x=", ""):
            correcta = True
            mensaje = f"✅ Resultado correcto, pero recuerda escribirlo como: {ejercicio['respuesta']}"

    if correcta:
        st.success(mensaje)
        st.session_state.aciertos += 1
        resultado = "✔️"
    else:
        st.error(f"❌ La respuesta correcta era: {ejercicio['respuesta']}")
        st.session_state.errores += 1
        resultado = "❌"

    # Agregar al historial
    st.session_state.historial.append({
        "Tema": ejercicio['tema'],
        "Enunciado": ejercicio['enunciado'],
        "Tu respuesta": respuesta_usuario,
        "Correcta": ejercicio['respuesta'],
        "Resultado": resultado
    })

# Progreso
st.markdown("---")
st.subheader("📊 Tu progreso")
st.write(f"✅ Aciertos: {st.session_state.aciertos}")
st.write(f"❌ Errores: {st.session_state.errores}")

total_resueltos = st.session_state.aciertos + st.session_state.errores

if total_resueltos > 0:
    porcentaje = int((st.session_state.aciertos / total_resueltos) * 100)
    st.write(f"📈 Porcentaje de aciertos: **{porcentaje}%**")

    # Mostrar tabla de revisión
    st.markdown("### 🧾 Revisión de tus respuestas")
    df_historial = pd.DataFrame(st.session_state.historial)
    st.dataframe(df_historial, use_container_width=True)

    # Evaluación y sugerencia
    st.markdown("### 🎖️ Evaluación final")

    if porcentaje >= 90:
        st.success("🏅 ¡Excelente trabajo! Has dominado estos ejercicios.")
    elif porcentaje >= 70:
        st.info("💪 ¡Muy bien! Vas por buen camino. Aún puedes perfeccionarte.")
    else:
        st.warning("✨ No te rindas. ¡Puedes mejorar con práctica!")

    # Detectar temas fallados
    temas_errores = [
        h["Tema"] for h in st.session_state.historial if h["Resultado"] == "❌"
    ]
    if temas_errores:
        tema_recomendado = Counter(temas_errores).most_common(1)[0][0]
        st.markdown(f"📚 Te sugerimos repasar el tema: **{tema_recomendado}**")
        st.markdown("Puedes practicar con el libro **Álgebra de Baldor** o buscar ejercicios interactivos en línea.")

# Siguiente ejercicio
if st.button("Siguiente ejercicio ➡️"):
    st.session_state.ejercicio_actual = df_filtrado.sample(1).iloc[0]
    st.rerun()
