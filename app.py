import os
import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
import datos_bolivar
from motor_estructura import GestorEstructura, ROLES_CUPULA

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="Estructura EC Bolívar",
    page_icon="🏛️",
    layout="wide"
)

# --- ESTILOS INSTITUCIONALES ---
st.markdown("""
<style>
.ec-banner {
    background: linear-gradient(90deg, #0B2545 0%, #133B6B 100%);
    padding: 16px 24px;
    border-radius: 10px;
    border-bottom: 4px solid #F2C94C;
    margin-bottom: 20px;
}
.ec-seccion {
    color: #0B2545;
    border-left: 4px solid #F2C94C;
    padding-left: 10px;
    margin-top: 10px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# --- CONEXIÓN SEGURA CON GOOGLE SHEETS (VIA STREAMLIT SECRETS) ---
@st.cache_resource
def conectar_sistema():
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    credenciales_dict = dict(st.secrets["gcp_service_account"])
    creds = Credentials.from_service_account_info(credenciales_dict, scopes=scopes)
    cliente = gspread.authorize(creds)
    archivo = cliente.open_by_url("https://docs.google.com/spreadsheets/d/1PSgX8XsvFKu1DZwJmb69k5_8mkXrjeTIjikq-c9XOPw/edit?gid=0#gid=0")
    hoja_activistas = archivo.worksheet("Hoja 1")
    hoja_usuarios = archivo.worksheet("Usuarios")
    return GestorEstructura(hoja_activistas, hoja_usuarios)

try:
    sistema = conectar_sistema()
except Exception as e:
    st.error(f"Error de conexión con la base de datos: {e}")
    st.stop()

# --- ENCABEZADO CON LOGO ---
col_logo, col_titulo = st.columns([1, 6])
with col_logo:
    if os.path.exists("Logo_EC_Bolivar.png"):
        st.image("Logo_EC_Bolivar.png", width=110)
with col_titulo:
    st.markdown("""
    <div class='ec-banner'>
        <h2 style='color: #FFFFFF; margin: 0;'>ENCUENTRO CIUDADANO – <span style='color: #F2C94C;'>ESTADO BOLÍVAR</span></h2>
        <span style='color: #DCE6F2; font-size: 14px;'>Sistema Regional de Registro, Control Territorial y Estructura</span>
    </div>
    """, unsafe_allow_html=True)

# --- ESTADO DE SESIÓN ---
if "sesion" not in st.session_state:
    st.session_state.sesion = None

# --- 1. CONTROL DE ACCESO ---
if not st.session_state.sesion:
    st.markdown("<h3 class='ec-seccion'>1. Control de Acceso</h3>", unsafe_allow_html=True)
    with st.form("form_login"):
        c1, c2 = st.columns(2)
        usr = c1.text_input("Usuario", placeholder="Ej: miguel_admin")
        pwd = c2.text_input("Clave", type="password")
        entrar = st.form_submit_button("Iniciar Sesión", type="primary")
        if entrar:
            try:
                st.session_state.sesion = sistema.autenticar(usr.strip(), pwd.strip())
                st.rerun()
            except Exception as e:
                st.error(f"❌ {e}")
    st.stop()

# --- BARRA DE USUARIO CONECTADO ---
sesion = st.session_state.sesion
c_info, c_salir = st.columns([5, 1])
c_info.success(f"🟢 **Conectado:** {sesion['nombre']} | **Rol:** {sesion['rol']} | **Jurisdicción:** {sesion['municipio_asignado']} ({sesion['parroquia_asignada']})")
if c_salir.button("Cerrar Sesión"):
    st.session_state.sesion = None
    st.rerun()

# --- PESTAÑAS PRINCIPALES ---
tabs = ["📝 Planilla de Inscripción", "📋 Consulta y Gestión Territorial"]
if sesion["rol"] in ROLES_CUPULA:
    tabs.append("👥 Gestión de Usuarios (Cúpula)")

pestanas = st.tabs(tabs)

# --- TAB 1: PLANILLA DE INSCRIPCIÓN ---
with pestanas[0]:
    st.markdown("<h3 class='ec-seccion'>Planilla de Inscripción</h3>", unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    nombre = col1.text_input("Nombre")
    apellido = col2.text_input("Apellido")
    cedula = col3.text_input("Cédula", placeholder="Ej: 15123456")
    telefono = col4.text_input("Teléfono", placeholder="Ej: 04249591699")

    col5, col6, col7 = st.columns(3)
    nivel = col5.selectbox("Nivel", datos_bolivar.NIVELES_ESTRUCTURA)
    municipio = col6.selectbox("Municipio", list(datos_bolivar.BOLIVAR_TERRITORIO.keys()))
    parroquia = col7.selectbox("Parroquia", datos_bolivar.BOLIVAR_TERRITORIO[municipio])

    cargo = st.selectbox("Cargo", datos_bolivar.CARGOS_ESTRUCTURA)

    if st.button("✅ Inscribir Activista", type="primary"):
        try:
            ficha = sistema.inscribir_activista(
                sesion=sesion,
                nombre=nombre,
                apellido=apellido,
                cedula=cedula,
                telefono=telefono,
                nivel=nivel,
                municipio=municipio,
                parroquia=parroquia,
                cargo=cargo
            )
            st.success(f"Registro guardado con éxito ({ficha.estatus}).")
        except Exception as e:
            st.error(f"❌ Error: {e}")

# --- TAB 2: CONSULTA Y GESTIÓN TERRITORIAL ---
with pestanas[1]:
    st.markdown("<h3 class='ec-seccion'>Consulta y Gestión Territorial</h3>", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    muni_sel = f1.selectbox("Filtrar Municipio", ["TODOS"] + list(datos_bolivar.BOLIVAR_TERRITORIO.keys()))
    opciones_parr = ["TODAS"] if muni_sel == "TODOS" else ["TODAS"] + datos_bolivar.BOLIVAR_TERRITORIO[muni_sel]
    parr_sel = f2.selectbox("Filtrar Parroquia", opciones_parr)
    est_sel = f3.selectbox("Filtrar Estatus", ["TODOS", "PENDIENTE", "APROBADO"])

    try:
        lista_base = sistema.consultar_data(sesion)
        filtrados = []
        for idx, r in enumerate(lista_base):
            fila = {str(k).strip().lower(): str(v).strip() for k, v in r.items()}
            if muni_sel != "TODOS" and fila.get("municipio", "").upper() != muni_sel.upper():
                continue
            if parr_sel != "TODAS" and fila.get("parroquia", "").upper() != parr_sel.upper():
                continue
            if est_sel != "TODOS" and fila.get("estatus", "").upper() != est_sel.upper():
                continue
            fila["índice"] = idx
            filtrados.append(fila)

        st.info(f"📋 Registros encontrados: **{len(filtrados)}** (de {len(lista_base)} visibles para tu rol)")
        if filtrados:
            st.dataframe(filtrados, use_container_width=True, hide_index=True)

        if sesion["rol"] in ROLES_CUPULA and lista_base:
            st.divider()
            a1, a2, a3 = st.columns([1, 1, 1])
            idx_accion = a1.number_input("Índice # de ficha", min_value=0, max_value=len(lista_base)-1, step=1)
            if a2.button("🟠 Aprobar Ficha"):
                try:
                    sistema.aprobar_activista(sesion, int(idx_accion))
                    st.success(f"Ficha #{idx_accion} aprobada.")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ {e}")
            if a3.button("🔴 Eliminar Ficha"):
                try:
                    sistema.eliminar_activista(sesion, int(idx_accion))
                    st.warning(f"Ficha #{idx_accion} eliminada.")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ {e}")
    except Exception as e:
        st.error(f"❌ Error al consultar: {e}")

# --- TAB 3: GESTIÓN DE USUARIOS (SOLO CÚPULA) ---
if sesion["rol"] in ROLES_CUPULA:
    with pestanas[2]:
        st.markdown("<h3 class='ec-seccion'>Gestión y Creación de Usuarios (Cúpula)</h3>", unsafe_allow_html=True)
        usuarios_activos = sistema.listar_usuarios(sesion)
        st.write(f"👥 **Usuarios activos en el sistema:** {len(usuarios_activos)}")
        st.dataframe(usuarios_activos, use_container_width=True, hide_index=True)

        st.divider()
        col_crear, col_borrar = st.columns(2)

        with col_crear:
            st.subheader("Crear Nuevo Usuario")
            u_cod = st.text_input("Código de Usuario", placeholder="Ej: PRES_CARONI")
            u_pwd = st.text_input("Contraseña", type="password", key="pwd_nuevo")
            u_nom = st.text_input("Nombre y Apellido")
            u_rol = st.selectbox("Rol", ["PRESIDENTE_MUNICIPAL", "PRESIDENTE_PARROQUIAL", "COORD_ORG_REGIONAL", "PRESIDENTE_REGIONAL"])
            u_mun = st.selectbox("Municipio Asignado", ["TODOS"] + list(datos_bolivar.BOLIVAR_TERRITORIO.keys()))
            op_p_usr = ["TODAS"] if u_mun == "TODOS" else ["TODAS"] + datos_bolivar.BOLIVAR_TERRITORIO[u_mun]
            u_par = st.selectbox("Parroquia Asignada", op_p_usr)

            if st.button("➕ Crear Usuario", type="primary"):
                try:
                    sistema.crear_usuario(sesion, u_cod, u_pwd, u_nom, u_rol, u_mun, u_par)
                    st.success(f"Usuario {u_cod.upper()} creado correctamente.")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ {e}")

        with col_borrar:
            st.subheader("Eliminar Usuario")
            u_del = st.text_input("Código de Usuario a Eliminar", placeholder="Ej: PRES_JOSE_A_P")
            if st.button("🗑️ Eliminar Usuario"):
                try:
                    msg = sistema.eliminar_usuario(sesion, u_del)
                    st.warning(msg)
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ {e}")

st.divider()
st.caption("Sistema Regional de Gestión y Estructura Territorial — Encuentro Ciudadano Bolívar | Desarrollado por Miguel E. Botelho — Abogado y Analista Laboral")
