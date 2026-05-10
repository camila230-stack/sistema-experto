import streamlit as st
from pyDatalog import pyDatalog

# ──────────────────────────────────────────────
# Configuración de la página
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Sistema Experto – Evaluación Académica",
    page_icon="🎓",
    layout="wide",
)

st.title("🎓 Sistema Experto – Evaluación Académica Universitaria")
st.caption("Ejercicio 1 · pyDatalog + Streamlit")

# ──────────────────────────────────────────────
# Inicializar pyDatalog (se corre una sola vez)
# ──────────────────────────────────────────────
@st.cache_resource
def inicializar_sistema():
    pyDatalog.clear()

    # Declarar todos los predicados
    pyDatalog.create_terms(
        # Hechos base
        'promedio_aprobatorio, promedio_desaprobatorio, asistencia_suficiente, '
        'asistencia_baja, proyecto_entregado, participacion_destacada, '
        'situacion_vulnerable, '
        # Conclusiones inferidas
        'aprueba, desaprueba, observacion_inasistencia, habilitado_cierre, '
        'postula_beca, reconocimiento_academico, no_habilitado_cierre, '
        'no_postula_beca, requiere_seguimiento, alta_prioridad_beca, '
        # Variable de consulta
        'X'
    )

    # ── HECHOS ──────────────────────────────────
    # Ana: promedio aprobatorio, asistencia suficiente, proyecto entregado, participación destacada
    +promedio_aprobatorio('Ana')
    +asistencia_suficiente('Ana')
    +proyecto_entregado('Ana')
    +participacion_destacada('Ana')

    # Luis: promedio desaprobatorio, asistencia suficiente
    +promedio_desaprobatorio('Luis')
    +asistencia_suficiente('Luis')

    # Carla: promedio aprobatorio, asistencia baja, proyecto entregado, situación vulnerable
    +promedio_aprobatorio('Carla')
    +asistencia_baja('Carla')
    +proyecto_entregado('Carla')
    +situacion_vulnerable('Carla')

    # Pedro: promedio aprobatorio, asistencia suficiente, proyecto entregado, situación vulnerable
    +promedio_aprobatorio('Pedro')
    +asistencia_suficiente('Pedro')
    +proyecto_entregado('Pedro')
    +situacion_vulnerable('Pedro')

    # María: promedio aprobatorio, asistencia suficiente, sin proyecto, participación destacada
    +promedio_aprobatorio('Maria')
    +asistencia_suficiente('Maria')
    +participacion_destacada('Maria')
    # María NO entregó proyecto → no se agrega +proyecto_entregado('Maria')

    # ── REGLAS ──────────────────────────────────
    # R1: promedio aprobatorio + asistencia suficiente → aprueba
    aprueba(X) <= promedio_aprobatorio(X) & asistencia_suficiente(X)

    # R2: promedio desaprobatorio → desaprueba
    desaprueba(X) <= promedio_desaprobatorio(X)

    # R3: asistencia baja → observación por inasistencia
    observacion_inasistencia(X) <= asistencia_baja(X)

    # R4: aprueba + proyecto entregado → habilitado para cierre académico
    habilitado_cierre(X) <= aprueba(X) & proyecto_entregado(X)

    # R5: aprueba + vulnerable + habilitado cierre → puede postular a beca
    postula_beca(X) <= aprueba(X) & situacion_vulnerable(X) & habilitado_cierre(X)

    # R6: aprueba + participación destacada → reconocimiento académico
    reconocimiento_academico(X) <= aprueba(X) & participacion_destacada(X)

    # R7/R8: desaprueba → no postula beca (se usará lógicamente en consultas)
    # R9: observación por inasistencia → requiere seguimiento académico
    requiere_seguimiento(X) <= observacion_inasistencia(X)

    # R10: postula beca + participación destacada → alta prioridad de beca
    alta_prioridad_beca(X) <= postula_beca(X) & participacion_destacada(X)

    return True

inicializar_sistema()

# ──────────────────────────────────────────────
# Helper para formatear resultados
# ──────────────────────────────────────────────
def lista_resultado(query_result):
    """Convierte el resultado pyDatalog a lista limpia de nombres."""
    return [row[0] for row in query_result] if query_result else []

def mostrar_resultado(etiqueta, nombres):
    if nombres:
        st.success(f"**{etiqueta}:** {', '.join(nombres)}")
    else:
        st.info(f"**{etiqueta}:** _(ninguno)_")

# ──────────────────────────────────────────────
# SECCIÓN 1: Conclusiones generales
# ──────────────────────────────────────────────
st.header("📊 Conclusiones generales del sistema")

col1, col2 = st.columns(2)

with col1:
    st.subheader("✅ Aprobados")
    mostrar_resultado("Aprueba el curso", lista_resultado(aprueba(X)))

    st.subheader("❌ Desaprobados")
    mostrar_resultado("Desaprueba el curso", lista_resultado(desaprueba(X)))

    st.subheader("📋 Habilitados para cierre académico")
    mostrar_resultado("Habilitado para cierre", lista_resultado(habilitado_cierre(X)))

    st.subheader("⚠️ Observación por inasistencia")
    mostrar_resultado("Observación inasistencia", lista_resultado(observacion_inasistencia(X)))

with col2:
    st.subheader("💰 Pueden postular a beca")
    mostrar_resultado("Postula a beca", lista_resultado(postula_beca(X)))

    st.subheader("🏅 Reconocimiento académico")
    mostrar_resultado("Reconocimiento académico", lista_resultado(reconocimiento_academico(X)))

    st.subheader("🔍 Requieren seguimiento académico")
    mostrar_resultado("Requiere seguimiento", lista_resultado(requiere_seguimiento(X)))

    st.subheader("⭐ Alta prioridad de beca")
    mostrar_resultado("Alta prioridad de beca", lista_resultado(alta_prioridad_beca(X)))

st.divider()

# ──────────────────────────────────────────────
# SECCIÓN 2: Consultas específicas
# ──────────────────────────────────────────────
st.header("🔎 Consultas específicas")

consultas = [
    ("¿Ana está habilitada para cierre académico?",   bool(habilitado_cierre('Ana'))),
    ("¿Luis desaprueba el curso?",                    bool(desaprueba('Luis'))),
    ("¿Carla puede postular a beca?",                 bool(postula_beca('Carla'))),
    ("¿Pedro puede postular a beca?",                 bool(postula_beca('Pedro'))),
    ("¿María recibe reconocimiento académico?",        bool(reconocimiento_academico('Maria'))),
    ("¿Carla requiere seguimiento académico?",         bool(requiere_seguimiento('Carla'))),
]

for pregunta, respuesta in consultas:
    icono = "✅" if respuesta else "❌"
    resp_texto = "**Sí**" if respuesta else "**No**"
    st.markdown(f"{icono} {pregunta} → {resp_texto}")

st.divider()

# ──────────────────────────────────────────────
# SECCIÓN 3: Consulta personalizada interactiva
# ──────────────────────────────────────────────
st.header("🧪 Consulta personalizada")

estudiantes = ["Ana", "Luis", "Carla", "Pedro", "Maria"]
predicados = {
    "Aprueba el curso":             aprueba,
    "Desaprueba el curso":          desaprueba,
    "Habilitado para cierre":       habilitado_cierre,
    "Observación por inasistencia": observacion_inasistencia,
    "Puede postular a beca":        postula_beca,
    "Reconocimiento académico":     reconocimiento_academico,
    "Requiere seguimiento":         requiere_seguimiento,
    "Alta prioridad de beca":       alta_prioridad_beca,
}

col_a, col_b = st.columns(2)
with col_a:
    estudiante_sel = st.selectbox("Selecciona un estudiante:", estudiantes)
with col_b:
    predicado_sel = st.selectbox("Selecciona una condición:", list(predicados.keys()))

if st.button("🔍 Consultar"):
    pred_fn = predicados[predicado_sel]
    resultado = bool(pred_fn(estudiante_sel))
    if resultado:
        st.success(f"✅ **{estudiante_sel}** cumple la condición: *{predicado_sel}*")
    else:
        st.error(f"❌ **{estudiante_sel}** NO cumple la condición: *{predicado_sel}*")

st.divider()

# ──────────────────────────────────────────────
# SECCIÓN 4: Tabla resumen de hechos
# ──────────────────────────────────────────────
with st.expander("📄 Ver hechos registrados en el sistema"):
    import pandas as pd

    datos = {
        "Estudiante":              ["Ana", "Luis", "Carla", "Pedro", "María"],
        "Promedio aprobatorio":    ["✅", "❌", "✅", "✅", "✅"],
        "Asistencia suficiente":   ["✅", "✅", "❌", "✅", "✅"],
        "Proyecto entregado":      ["✅", "❌", "✅", "✅", "❌"],
        "Participación destacada": ["✅", "❌", "❌", "❌", "✅"],
        "Situación vulnerable":    ["❌", "❌", "✅", "✅", "❌"],
    }
    st.dataframe(pd.DataFrame(datos), use_container_width=True, hide_index=True)