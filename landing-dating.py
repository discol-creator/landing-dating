import streamlit as st
import sqlite3
import urllib.parse
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# ==========================
# CONFIGURACIÓN
# ==========================

st.set_page_config(page_title="Valoración 1:1 | Justicia y Accesibilidad", layout="centered")

WHATSAPP_NUMERO = "573116651518"
EMAIL_REMITENTE = "tucorreo@gmail.com"   # ← CAMBIAR
EMAIL_APP_PASSWORD = "tu_app_password"   # ← CAMBIAR
EMAIL_DESTINO_NOTIFICACION = "tucorreo@gmail.com"

# ==========================
# BASE DE DATOS
# ==========================

conn = sqlite3.connect("valoraciones.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS solicitudes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT,
    telefono TEXT,
    email TEXT,
    servicio TEXT,
    duracion TEXT,
    descripcion TEXT,
    fecha TEXT
)
""")

conn.commit()

# ==========================
# ESTILO MINIMALISTA
# ==========================

st.markdown("""
<style>
h1 {
    font-weight: 600;
    text-align: center;
}
.block-container {
    padding-top: 2rem;
}
button {
    border-radius: 8px !important;
}
</style>
""", unsafe_allow_html=True)

# ==========================
# HERO
# ==========================

st.title("Valoración Estratégica 1:1")
st.markdown("""
Una conversación breve y estructurada para analizar tu caso y definir la mejor ruta jurídica o administrativa.

Duración: 10 o 15 minutos.
""")

st.divider()

# ==========================
# FORMULARIO
# ==========================

with st.form("form_valoracion"):

    nombre = st.text_input("Nombre completo *")
    telefono = st.text_input("Número de contacto *")
    email = st.text_input("Correo electrónico *")

    servicio = st.selectbox(
        "Servicio relacionado con tu caso *",
        [
            "Solicitud de Ajustes Razonables (Ley 1618)",
            "Eliminación de Reportes Negativos",
            "Arquitectura de Derechos de Petición",
            "Otro"
        ]
    )

    duracion = st.radio(
        "Duración de la valoración",
        ["10 minutos", "15 minutos"]
    )

    descripcion = st.text_area(
        "Describe brevemente tu caso *",
        placeholder="Máximo 5 líneas..."
    )

    enviar = st.form_submit_button("Solicitar valoración")

# ==========================
# ENVÍO
# ==========================

if enviar:

    if not nombre or not telefono or not email or not descripcion:
        st.warning("Por favor completa todos los campos obligatorios.")
    else:

        # Guardar en BD
        c.execute("""
        INSERT INTO solicitudes
        (nombre, telefono, email, servicio, duracion, descripcion, fecha)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            nombre,
            telefono,
            email,
            servicio,
            duracion,
            descripcion,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))
        conn.commit()

        # ==========================
        # CORREO CONFIRMACIÓN
        # ==========================

        asunto = "Confirmación de solicitud - Valoración 1:1"

        cuerpo_usuario = f"""
Hola {nombre},

Hemos recibido tu solicitud de valoración 1:1.

Servicio: {servicio}
Duración: {duracion}

En breve recibirás confirmación para agendar tu espacio.

Gracias por confiar.
"""

        cuerpo_admin = f"""
Nueva solicitud de valoración:

Nombre: {nombre}
Teléfono: {telefono}
Email: {email}

Servicio: {servicio}
Duración: {duracion}

Descripción:
{descripcion}
"""

        try:
            msg_usuario = MIMEMultipart()
            msg_usuario["From"] = EMAIL_REMITENTE
            msg_usuario["To"] = email
            msg_usuario["Subject"] = asunto
            msg_usuario.attach(MIMEText(cuerpo_usuario, "plain"))

            msg_admin = MIMEMultipart()
            msg_admin["From"] = EMAIL_REMITENTE
            msg_admin["To"] = EMAIL_DESTINO_NOTIFICACION
            msg_admin["Subject"] = "Nueva solicitud de valoración"
            msg_admin.attach(MIMEText(cuerpo_admin, "plain"))

            servidor = smtplib.SMTP("smtp.gmail.com", 587)
            servidor.starttls()
            servidor.login(EMAIL_REMITENTE, EMAIL_APP_PASSWORD)
            servidor.send_message(msg_usuario)
            servidor.send_message(msg_admin)
            servidor.quit()

        except:
            st.error("Error enviando correo. Verifica configuración.")

        # ==========================
        # WHATSAPP
        # ==========================

        mensaje = f"""
Nueva solicitud de valoración 1:1

Nombre: {nombre}
Teléfono: {telefono}
Servicio: {servicio}
Duración: {duracion}
"""

        mensaje_codificado = urllib.parse.quote(mensaje)
        url_whatsapp = f"https://wa.me/{WHATSAPP_NUMERO}?text={mensaje_codificado}"

        st.success("Solicitud enviada correctamente.")

        st.markdown(f"[Abrir WhatsApp para confirmar]({url_whatsapp})")

        st.markdown(
            f"""
            <script>
                window.open("{url_whatsapp}", "_blank");
            </script>
            """,
            unsafe_allow_html=True
        )