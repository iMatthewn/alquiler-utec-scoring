"""
STARTUP UTEC - Marketplace de Alquiler con Scoring de Inquilinos
Versión Simplificada - Solo Streamlit
"""

import streamlit as st
import json
import os
import uuid
from datetime import datetime
import pandas as pd
import plotly.express as px

# ==================== CONFIGURACIÓN ====================
st.set_page_config(
    page_title="UTEC Alquiler Scoring",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== INICIALIZAR DATOS ====================
def inicializar_archivos():
    """Crea archivos JSON si no existen"""
    archivos = {
        "data/propiedades.json": [],
        "data/propietarios.json": [],
        "data/inquilinos.json": [],
        "data/solicitudes.json": []
    }
    
    for archivo, default in archivos.items():
        if not os.path.exists(archivo):
            os.makedirs("data", exist_ok=True)
            with open(archivo, "w", encoding="utf-8") as f:
                json.dump(default, f, indent=2, ensure_ascii=False)

def cargar_datos(archivo):
    """Carga datos desde JSON"""
    try:
        with open(f"data/{archivo}", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def guardar_datos(archivo, datos):
    """Guarda datos en JSON"""
    with open(f"data/{archivo}", "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)

# ==================== MOTOR DE SCORING ====================
def calcular_score(inquilino_data):
    """
    Calcula puntaje de 0-100 basado en:
    - Capacidad de pago: 30%
    - Historial crediticio: 25%
    - Estabilidad laboral: 15%
    - Nivel de endeudamiento: 10%
    - Historial alquileres: 10%
    - Verificación docs: 5%
    - Comportamiento plataforma: 5%
    """
    puntaje = 0
    detalles = {}
    
    # 1. Capacidad de pago (30%) - Relación alquiler/ingreso
    ingreso = inquilino_data.get("ingresos_mensuales", 0)
    alquiler_deseado = inquilino_data.get("alquiler_deseado", 0)
    
    if ingreso > 0:
        relacion = alquiler_deseado / ingreso
        if relacion <= 0.30:
            capacidad = 30
            nivel = "Excelente (<30% del ingreso)"
        elif relacion <= 0.40:
            capacidad = 20
            nivel = "Aceptable (30-40% del ingreso)"
        elif relacion <= 0.50:
            capacidad = 10
            nivel = "Precavido (40-50% del ingreso)"
        else:
            capacidad = 0
            nivel = "Riesgoso (>50% del ingreso)"
    else:
        capacidad = 0
        nivel = "Sin ingresos declarados"
    
    puntaje += capacidad
    detalles["Capacidad de pago (30%)"] = {"puntaje": capacidad, "nivel": nivel}
    
    # 2. Estabilidad laboral (15%)
    empleo = inquilino_data.get("tipo_empleo", "")
    antiguedad = inquilino_data.get("antiguedad_laboral", "")
    
    if empleo == "Planilla formal" and antiguedad in ["3-5 años", "> 5 años"]:
        estabilidad = 15
        nivel = "Alta estabilidad"
    elif empleo == "Planilla formal":
        estabilidad = 12
        nivel = "Estable"
    elif empleo == "Empresario":
        estabilidad = 10
        nivel = "Empresario"
    elif empleo == "Independiente con sustento":
        estabilidad = 8
        nivel = "Independiente formal"
    else:
        estabilidad = 5
        nivel = "Baja estabilidad"
    
    puntaje += estabilidad
    detalles["Estabilidad laboral (15%)"] = {"puntaje": estabilidad, "nivel": nivel}
    
    # 3. Nivel de endeudamiento (10%)
    deuda = inquilino_data.get("nivel_endeudamiento", "")
    
    if deuda == "Sin deudas":
        endeudamiento = 10
        nivel = "Sin deudas"
    elif deuda == "Menos del 20% de ingresos":
        endeudamiento = 8
        nivel = "Endeudamiento bajo"
    elif deuda == "20-40% de ingresos":
        endeudamiento = 5
        nivel = "Endeudamiento medio"
    else:
        endeudamiento = 0
        nivel = "Alto endeudamiento"
    
    puntaje += endeudamiento
    detalles["Nivel de endeudamiento (10%)"] = {"puntaje": endeudamiento, "nivel": nivel}
    
    # 4. Historial de alquileres (10%)
    historial = inquilino_data.get("historial_alquileres", "")
    
    if historial in ["Más de 5 años", "3-5 años"]:
        historial_score = 10
        nivel = "Excelente historial"
    elif historial in ["1-3 años"]:
        historial_score = 7
        nivel = "Buen historial"
    elif historial in ["1 año o menos"]:
        historial_score = 5
        nivel = "Historial reciente"
    else:
        historial_score = 3
        nivel = "Sin historial previo"
    
    puntaje += historial_score
    detalles["Historial alquileres (10%)"] = {"puntaje": historial_score, "nivel": nivel}
    
    # 5. Verificación documentos (5%) - Asumimos que sí por ahora
    verificacion = 5
    puntaje += verificacion
    detalles["Verificación documentos (5%)"] = {"puntaje": verificacion, "nivel": "Documentos verificados"}
    
    # 6. Comportamiento (5%) - Base para nuevos
    comportamiento = 5
    puntaje += comportamiento
    detalles["Comportamiento plataforma (5%)"] = {"puntaje": comportamiento, "nivel": "Perfil completo"}
    
    # Nota: Historial crediticio (25%) se simula basado en empleo y deudas
    # Score base para simular historial crediticio
    if empleo in ["Planilla formal", "Empresario"] and deuda in ["Sin deudas", "Menos del 20% de ingresos"]:
        crediticio = 25
        nivel_cred = "Buen historial crediticio"
    elif empleo == "Planilla formal":
        crediticio = 18
        nivel_cred = "Historial crediticio regular"
    else:
        crediticio = 10
        nivel_cred = "Historial crediticio limitado"
    
    puntaje += crediticio
    detalles["Historial crediticio (25%)"] = {"puntaje": crediticio, "nivel": nivel_cred}
    
    return min(puntaje, 100), detalles

# ==================== INTERFAZ PRINCIPAL ====================
def main():
    # Sidebar para navegación
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/6190/6190562.png", width=80)
    st.sidebar.title("🏠 UTEC Alquiler Scoring")
    st.sidebar.markdown("---")
    
    # Selector de modo
    modo = st.sidebar.radio(
        "¿Quién eres?",
        ["🔍 Buscar Alquiler (Inquilino)", "🏢 Publicar Propiedad (Propietario)", "📊 Dashboard General"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.caption("© 2026 UTEC - Gerencia de Productos Digitales")
    st.sidebar.caption("Marketplace con Scoring de Confianza")
    
    if modo == "🔍 Buscar Alquiler (Inquilino)":
        modo_inquilino()
    elif modo == "🏢 Publicar Propiedad (Propietario)":
        modo_propietario()
    else:
        modo_dashboard()

# ==================== MODO INQUILINO ====================
def modo_inquilino():
    st.title("🔍 Encuentra tu próximo hogar")
    st.markdown("**Sistema de Confianza:** Calcula tu puntaje y accede a mejores propiedades")
    
    # Verificar si ya tiene score
    if "score_inquilino" not in st.session_state:
        st.session_state.score_inquilino = None
        st.session_state.datos_inquilino = None
    
    # Pestañas
    tab1, tab2, tab3 = st.tabs(["📊 Calcular mi Score", "🏠 Buscar Propiedades", "📋 Mis Postulaciones"])
    
    with tab1:
        calcular_score_inquilino()
    
    with tab2:
        if st.session_state.score_inquilino:
            buscar_propiedades()
        else:
            st.warning("⚠️ Primero calcula tu puntaje en la pestaña 'Calcular mi Score'")
    
    with tab3:
        if st.session_state.score_inquilino:
            ver_mis_postulaciones()
        else:
            st.info("Calcula tu score para comenzar")

def calcular_score_inquilino():
    st.subheader("📊 Completa tus datos para obtener tu puntaje de confianza")
    
    with st.form("form_inquilino"):
        col1, col2 = st.columns(2)
        
        with col1:
            nombre = st.text_input("Nombre completo*")
            dni = st.text_input("DNI*")
            telefono = st.text_input("Teléfono*")
            email = st.text_input("Email*")
        
        with col2:
            ingreso_mensual = st.number_input("Ingreso mensual neto (S/)*", min_value=0, step=500, value=3000)
            alquiler_deseado = st.number_input("Presupuesto para alquiler (S/)*", min_value=0, step=100, value=1000)
        
        st.markdown("---")
        col3, col4 = st.columns(2)
        
        with col3:
            tipo_empleo = st.selectbox("Tipo de empleo*", 
                ["Planilla formal", "Independiente con sustento", "Empresario", "Trabajo informal", "Otro"])
            
            antiguedad_laboral = st.selectbox("Antigüedad laboral",
                ["< 6 meses", "6-12 meses", "1-3 años", "3-5 años", "> 5 años"])
        
        with col4:
            nivel_endeudamiento = st.selectbox("Nivel de endeudamiento",
                ["Sin deudas", "Menos del 20% de ingresos", "20-40% de ingresos", "Más del 40% de ingresos"])
            
            historial_alquiler = st.selectbox("Historial de alquileres previos",
                ["Nunca alquilé", "1 año o menos", "1-3 años", "3-5 años", "Más de 5 años"])
        
        acepta_terminos = st.checkbox("Acepto que mi información sea verificada para generar mi puntaje de confianza")
        
        submitted = st.form_submit_button("🎯 Calcular mi Score", type="primary", use_container_width=True)
        
        if submitted:
            if not all([nombre, dni, telefono, email, ingreso_mensual > 0, alquiler_deseado > 0]):
                st.error("❌ Por favor completa todos los campos obligatorios")
                return
            
            if not acepta_terminos:
                st.error("❌ Debes aceptar los términos para continuar")
                return
            
            # Calcular score
            datos = {
                "id": str(uuid.uuid4()),
                "nombre": nombre,
                "dni": dni,
                "telefono": telefono,
                "email": email,
                "ingresos_mensuales": ingreso_mensual,
                "alquiler_deseado": alquiler_deseado,
                "tipo_empleo": tipo_empleo,
                "antiguedad_laboral": antiguedad_laboral,
                "nivel_endeudamiento": nivel_endeudamiento,
                "historial_alquileres": historial_alquiler,
                "fecha_registro": datetime.now().isoformat()
            }
            
            score, detalles = calcular_score(datos)
            datos["score"] = score
            
            # Guardar en JSON
            inquilinos = cargar_datos("inquilinos.json")
            inquilinos.append(datos)
            guardar_datos("inquilinos.json", inquilinos)
            
            # Guardar en session
            st.session_state.score_inquilino = score
            st.session_state.datos_inquilino = datos
            st.session_state.detalles_score = detalles
            
            # Mostrar resultado
            st.success(f"✅ ¡Score calculado con éxito! Tu puntaje es: **{score}/100**")
            
            # Mostrar indicador visual
            col_a, col_b, col_c = st.columns([1, 2, 1])
            with col_b:
                if score >= 85:
                    st.success("### 🏆 PERFIL PREMIUM")
                    st.progress(score/100)
                    st.info("✨ Tienes excelente perfil. Los propietarios priorizarán tu solicitud.")
                elif score >= 70:
                    st.info("### ✅ PERFIL RECOMENDADO")
                    st.progress(score/100)
                    st.info("👍 Tienes buen perfil. Alta probabilidad de ser aceptado.")
                elif score >= 55:
                    st.warning("### ⚠️ PERFIL ACEPTABLE")
                    st.progress(score/100)
                    st.warning("📋 Perfil aceptable. Posiblemente pidan garantías adicionales.")
                else:
                    st.error("### ❌ PERFIL DE RIESGO")
                    st.progress(score/100)
                    st.error("🔍 Te recomendamos mejorar tu perfil financiero antes de postular.")
            
            # Mostrar desglose
            with st.expander("📊 Ver desglose del puntaje"):
                for factor, info in detalles.items():
                    st.metric(factor, f"{info['puntaje']} pts", help=info['nivel'])
            
            st.balloons()

def buscar_propiedades():
    st.subheader("🏠 Propiedades disponibles")
    
    propiedades = cargar_datos("propiedades.json")
    propiedades_disponibles = [p for p in propiedades if p.get("disponible", True)]
    
    if not propiedades_disponibles:
        st.info("No hay propiedades disponibles en este momento")
        return
    
    # Filtros
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        distrito_filter = st.multiselect("Distrito", list(set(p.get("distrito", "Otro") for p in propiedades_disponibles)))
    with col_f2:
        precio_max = st.number_input("Precio máximo (S/)", min_value=0, value=5000, step=500)
    with col_f3:
        habitaciones_filter = st.selectbox("Habitaciones", ["Todas", 1, 2, 3, 4])
    
    # Filtrar
    propiedades_filtradas = propiedades_disponibles
    if distrito_filter:
        propiedades_filtradas = [p for p in propiedades_filtradas if p.get("distrito") in distrito_filter]
    if precio_max > 0:
        propiedades_filtradas = [p for p in propiedades_filtradas if p.get("precio_alquiler", 0) <= precio_max]
    if habitaciones_filter != "Todas":
        propiedades_filtradas = [p for p in propiedades_filtradas if p.get("habitaciones") == habitaciones_filter]
    
    if not propiedades_filtradas:
        st.warning("No se encontraron propiedades con esos filtros")
        return
    
    # Mostrar propiedades
    for prop in propiedades_filtradas:
        with st.container():
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**📍 {prop.get('direccion', 'Dirección no especificada')}**")
                st.write(f"🏷️ {prop.get('distrito', 'Distrito no especificado')}")
                st.write(f"💰 **S/ {prop.get('precio_alquiler', 0):,.0f}** / mes")
            
            with col2:
                st.write(f"🛏️ {prop.get('habitaciones', 'N/A')} habitaciones")
                st.write(f"🚽 {prop.get('banios', 'N/A')} baños")
                st.write(f"📐 {prop.get('area', 'N/A')} m²")
            
            with col3:
                # Verificar compatibilidad con ingreso
                ingreso = st.session_state.datos_inquilino["ingresos_mensuales"]
                precio = prop.get("precio_alquiler", 0)
                relacion = precio / ingreso if ingreso > 0 else 1
                
                if relacion <= 0.30:
                    st.success("✅ Apto para tu ingreso")
                elif relacion <= 0.40:
                    st.warning("⚠️ Límite recomendado")
                else:
                    st.error("❌ Excede tu presupuesto")
                
                if st.button("📝 Postular", key=f"postular_{prop['id']}"):
                    postular_propiedad(prop)

def postular_propiedad(propiedad):
    """Registra una postulación a propiedad"""
    
    # Crear solicitud
    solicitud = {
        "id": str(uuid.uuid4()),
        "propiedad_id": propiedad["id"],
        "propietario_id": propiedad["propietario_id"],
        "inquilino_id": st.session_state.datos_inquilino["id"],
        "inquilino_nombre": st.session_state.datos_inquilino["nombre"],
        "inquilino_email": st.session_state.datos_inquilino["email"],
        "score": st.session_state.score_inquilino,
        "status": "pendiente",  # pendiente, visto, aceptado, rechazado
        "fecha_postulacion": datetime.now().isoformat()
    }
    
    # Guardar
    solicitudes = cargar_datos("solicitudes.json")
    solicitudes.append(solicitud)
    guardar_datos("solicitudes.json", solicitudes)
    
    st.success(f"✅ ¡Postulación enviada a {propiedad['direccion']}! El propietario revisará tu perfil.")
    st.balloons()

def ver_mis_postulaciones():
    st.subheader("📋 Mis postulaciones")
    
    inquilino_id = st.session_state.datos_inquilino["id"]
    solicitudes = cargar_datos("solicitudes.json")
    mis_solicitudes = [s for s in solicitudes if s.get("inquilino_id") == inquilino_id]
    
    if not mis_solicitudes:
        st.info("Aún no has postulado a ninguna propiedad")
        return
    
    for solicitud in mis_solicitudes:
        # Obtener datos de la propiedad
        propiedades = cargar_datos("propiedades.json")
        propiedad = next((p for p in propiedades if p["id"] == solicitud["propiedad_id"]), None)
        
        if propiedad:
            with st.container():
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**🏠 {propiedad.get('direccion', 'Sin dirección')}**")
                    st.write(f"💰 S/ {propiedad.get('precio_alquiler', 0):,.0f}/mes")
                    st.write(f"📅 Postulado: {solicitud['fecha_postulacion'][:10]}")
                with col2:
                    status = solicitud.get("status", "pendiente")
                    if status == "pendiente":
                        st.info("⏳ En revisión")
                    elif status == "visto":
                        st.warning("👀 Propietario ha visto tu perfil")
                    elif status == "aceptado":
                        st.success("✅ ¡Aceptado! El propietario te contactará")
                    else:
                        st.error("❌ Rechazado")
                st.divider()

# ==================== MODO PROPIETARIO ====================
def modo_propietario():
    st.title("🏢 Gestión de Propiedades")
    
    # Verificar si ya está logueado
    if "propietario_actual" not in st.session_state:
        st.session_state.propietario_actual = None
    
    if st.session_state.propietario_actual is None:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔐 Login")
            email_login = st.text_input("Email")
            if st.button("Iniciar Sesión", use_container_width=True):
                propietarios = cargar_datos("propietarios.json")
                prop = next((p for p in propietarios if p.get("email") == email_login), None)
                if prop:
                    st.session_state.propietario_actual = prop
                    st.success(f"✅ Bienvenido {prop['nombre']}")
                    st.rerun()
                else:
                    st.error("Email no encontrado. Regístrate primero")
        
        with col2:
            st.subheader("📝 Registro")
            with st.form("registro_propietario"):
                nombre = st.text_input("Nombre completo*")
                email = st.text_input("Email*")
                telefono = st.text_input("Teléfono*")
                
                submitted = st.form_submit_button("Registrarse", use_container_width=True)
                
                if submitted:
                    if not all([nombre, email, telefono]):
                        st.error("Completa todos los campos")
                    else:
                        nuevo_prop = {
                            "id": str(uuid.uuid4()),
                            "nombre": nombre,
                            "email": email,
                            "telefono": telefono,
                            "fecha_registro": datetime.now().isoformat()
                        }
                        propietarios = cargar_datos("propietarios.json")
                        propietarios.append(nuevo_prop)
                        guardar_datos("propietarios.json", propietarios)
                        st.session_state.propietario_actual = nuevo_prop
                        st.success("✅ Registro exitoso")
                        st.rerun()
    else:
        # Panel del propietario
        prop = st.session_state.propietario_actual
        st.sidebar.success(f"👋 Hola, {prop['nombre']}")
        if st.sidebar.button("Cerrar Sesión"):
            st.session_state.propietario_actual = None
            st.rerun()
        
        # Pestañas
        tab1, tab2, tab3 = st.tabs(["➕ Publicar Propiedad", "🏠 Mis Propiedades", "👥 Postulantes"])
        
        with tab1:
            publicar_propiedad()
        
        with tab2:
            ver_mis_propiedades()
        
        with tab3:
            ver_postulantes()

def publicar_propiedad():
    st.subheader("➕ Publicar nueva propiedad")
    
    with st.form("form_propiedad"):
        col1, col2 = st.columns(2)
        
        with col1:
            direccion = st.text_input("Dirección completa*")
            distrito = st.selectbox("Distrito", ["Miraflores", "San Isidro", "Surco", "Barranco", "La Molina", "San Borja", "Jesús María", "Otro"])
            precio_alquiler = st.number_input("Precio de alquiler (S/)*", min_value=0, step=100, value=1500)
        
        with col2:
            habitaciones = st.number_input("Número de habitaciones", min_value=1, step=1, value=2)
            banios = st.number_input("Número de baños", min_value=1, step=1, value=1)
            area = st.number_input("Área (m²)", min_value=20, step=10, value=80)
        
        descripcion = st.text_area("Descripción (opcional)", height=100)
        
        submitted = st.form_submit_button("Publicar Propiedad", type="primary", use_container_width=True)
        
        if submitted:
            if not direccion or precio_alquiler <= 0:
                st.error("Completa los campos obligatorios")
            else:
                nueva_prop = {
                    "id": str(uuid.uuid4()),
                    "propietario_id": st.session_state.propietario_actual["id"],
                    "direccion": direccion,
                    "distrito": distrito,
                    "precio_alquiler": precio_alquiler,
                    "habitaciones": habitaciones,
                    "banios": banios,
                    "area": area,
                    "descripcion": descripcion,
                    "disponible": True,
                    "fecha_publicacion": datetime.now().isoformat()
                }
                
                propiedades = cargar_datos("propiedades.json")
                propiedades.append(nueva_prop)
                guardar_datos("propiedades.json", propiedades)
                
                st.success("✅ ¡Propiedad publicada exitosamente!")
                st.balloons()

def ver_mis_propiedades():
    st.subheader("🏠 Mis propiedades")
    
    propietario_id = st.session_state.propietario_actual["id"]
    propiedades = cargar_datos("propiedades.json")
    mis_propiedades = [p for p in propiedades if p["propietario_id"] == propietario_id]
    
    if not mis_propiedades:
        st.info("Aún no has publicado ninguna propiedad")
        return
    
    for prop in mis_propiedades:
        with st.expander(f"📍 {prop['direccion']} - S/ {prop['precio_alquiler']:,.0f}/mes"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Distrito:** {prop['distrito']}")
                st.write(f"**Habitaciones:** {prop['habitaciones']}")
                st.write(f"**Baños:** {prop['banios']}")
                st.write(f"**Área:** {prop['area']} m²")
            with col2:
                # Contar postulantes
                solicitudes = cargar_datos("solicitudes.json")
                postulantes = [s for s in solicitudes if s["propiedad_id"] == prop["id"]]
                st.metric("📋 Postulantes", len(postulantes))
                
                if prop.get("disponible", True):
                    if st.button("🔴 Marcar como alquilada", key=f"alquilar_{prop['id']}"):
                        prop["disponible"] = False
                        propiedades = cargar_datos("propiedades.json")
                        for i, p in enumerate(propiedades):
                            if p["id"] == prop["id"]:
                                propiedades[i] = prop
                                break
                        guardar_datos("propiedades.json", propiedades)
                        st.success("Propiedad marcada como alquilada")
                        st.rerun()

def ver_postulantes():
    st.subheader("👥 Postulantes a mis propiedades")
    
    propietario_id = st.session_state.propietario_actual["id"]
    propiedades = cargar_datos("propiedades.json")
    mis_propiedades_ids = [p["id"] for p in propiedades if p["propietario_id"] == propietario_id]
    
    solicitudes = cargar_datos("solicitudes.json")
    postulaciones = [s for s in solicitudes if s["propiedad_id"] in mis_propiedades_ids]
    
    if not postulaciones:
        st.info("Aún no hay postulantes para tus propiedades")
        return
    
    # Selector de propiedad
    propiedades_dict = {p["id"]: p["direccion"] for p in propiedades if p["propietario_id"] == propietario_id}
    prop_seleccionada = st.selectbox(
        "Filtrar por propiedad",
        ["Todas"] + list(propiedades_dict.values())
    )
    
    if prop_seleccionada != "Todas":
        prop_id = [k for k, v in propiedades_dict.items() if v == prop_seleccionada][0]
        postulaciones = [s for s in postulaciones if s["propiedad_id"] == prop_id]
    
    for solicitud in postulaciones:
        propiedad = next((p for p in propiedades if p["id"] == solicitud["propiedad_id"]), None)
        
        with st.container():
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.write(f"**👤 {solicitud['inquilino_nombre']}**")
                st.write(f"📧 {solicitud['inquilino_email']}")
                st.write(f"🏠 {propiedad['direccion'] if propiedad else 'Propiedad no encontrada'}")
            
            with col2:
                score = solicitud["score"]
                if score >= 85:
                    st.success(f"🏆 Score: {score}/100")
                elif score >= 70:
                    st.info(f"✅ Score: {score}/100")
                elif score >= 55:
                    st.warning(f"⚠️ Score: {score}/100")
                else:
                    st.error(f"❌ Score: {score}/100")
            
            with col3:
                if solicitud["status"] == "pendiente":
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("✅ Aceptar", key=f"aceptar_{solicitud['id']}"):
                            solicitud["status"] = "aceptado"
                            solicitudes = cargar_datos("solicitudes.json")
                            for i, s in enumerate(solicitudes):
                                if s["id"] == solicitud["id"]:
                                    solicitudes[i] = solicitud
                                    break
                            guardar_datos("solicitudes.json", solicitudes)
                            st.success("Postulación aceptada")
                            st.rerun()
                    with col_b:
                        if st.button("❌ Rechazar", key=f"rechazar_{solicitud['id']}"):
                            solicitud["status"] = "rechazado"
                            solicitudes = cargar_datos("solicitudes.json")
                            for i, s in enumerate(solicitudes):
                                if s["id"] == solicitud["id"]:
                                    solicitudes[i] = solicitud
                                    break
                            guardar_datos("solicitudes.json", solicitudes)
                            st.warning("Postulación rechazada")
                            st.rerun()
                elif solicitud["status"] == "aceptado":
                    st.success("✓ Aceptado")
                else:
                    st.error("✗ Rechazado")
            
            st.divider()

# ==================== DASHBOARD GENERAL ====================
def modo_dashboard():
    st.title("📊 Dashboard del Marketplace")
    
    # Cargar datos
    propiedades = cargar_datos("propiedades.json")
    inquilinos = cargar_datos("inquilinos.json")
    solicitudes = cargar_datos("solicitudes.json")
    propietarios = cargar_datos("propietarios.json")
    
    # Métricas
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🏠 Propiedades activas", len([p for p in propiedades if p.get("disponible", True)]))
    with col2:
        st.metric("👥 Inquilinos registrados", len(inquilinos))
    with col3:
        st.metric("🏢 Propietarios", len(propietarios))
    with col4:
        st.metric("📋 Postulaciones", len(solicitudes))
    
    st.markdown("---")
    
    # Distribución de scores
    if inquilinos:
        st.subheader("📊 Distribución de Scores de Confianza")
        
        df_scores = pd.DataFrame([
            {"Nombre": i["nombre"][:20], "Score": i["score"]}
            for i in inquilinos if "score" in i
        ])
        
        if not df_scores.empty:
            fig = px.bar(df_scores, x="Nombre", y="Score", 
                        title="Puntajes de inquilinos",
                        color="Score", color_continuous_scale="Viridis",
                        range_y=[0, 100])
            st.plotly_chart(fig, use_container_width=True)
            
            # Estadísticas
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                promedio = df_scores["Score"].mean()
                st.metric("Score promedio", f"{promedio:.1f}/100")
            with col_b:
                premium = len([s for s in df_scores["Score"] if s >= 85])
                st.metric("Perfiles Premium", f"{premium} ({premium/len(df_scores)*100:.0f}%)")
            with col_c:
                riesgo = len([s for s in df_scores["Score"] if s < 55])
                st.metric("Perfiles de Riesgo", f"{riesgo} ({riesgo/len(df_scores)*100:.0f}%)")
    
    st.markdown("---")
    
    # Top propiedades con más postulaciones
    if solicitudes:
        st.subheader("🏆 Propiedades más populares")
        
        conteo = {}
        for s in solicitudes:
            conteo[s["propiedad_id"]] = conteo.get(s["propiedad_id"], 0) + 1
        
        top_prop = sorted(conteo.items(), key=lambda x: x[1], reverse=True)[:5]
        
        if top_prop:
            for prop_id, count in top_prop:
                propiedad = next((p for p in propiedades if p["id"] == prop_id), None)
                if propiedad:
                    st.write(f"**📍 {propiedad['direccion']}** - {count} postulaciones")

# ==================== EJECUTAR ====================
if __name__ == "__main__":
    inicializar_archivos()
    main()