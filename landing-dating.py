import streamlit as st
import sqlite3
import urllib.parse
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta, time

# ==========================
# CONFIGURACIÓN
# ==========================

st.set_page_config(page_title="Valoración Técnica 1:1", layout="centered")

WHATSAPP_NUMERO = "573116651518"

EMAIL_REMITENTE = "dicapacidad.colombia@gmail.com"        # CAMBIAR
EMAIL_APP_PASSWORD = "Discapacidad2024"        # CAMBIAR
EMAIL_DESTINO_NOTIFICACION = "dcreatiivomatt@gmail.com"

# ==========================
# BASE DE DATOS
# ==========================

conn = sqlite3.connect("booking.db", check_same_thread=False)
conn.row_factory = sqlite3.Row
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS reservas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT,
    telefono TEXT,
    email TEXT,
    servicio TEXT,
    fecha TEXT,
    hora TEXT,
    duracion TEXT,
    descripcion TEXT
)
""")

conn.commit()

# ==========================
# FUNCIONES
# ==========================

def generar_slots(fecha, duracion):
    inicio = datetime.combine(fecha, time(15, 0))
    fin = datetime.combine(fecha, time(18, 0))

    delta = timedelta(minutes=10 if duracion == "10 minutos" else 15)

    slots = []
    while inicio + delta <= fin:
        slots.append(inicio.strftime("%H:%M"))
        inicio += delta

    return slots

def obtener_slots_disponibles(fecha, duracion):
    todos = generar_slots(fecha, duracion)

    c.execute("SELECT hora FROM reservas WHERE fecha=?", (fecha.strftime("%Y-%m-%d"),))
    ocupados = [row["hora"] for row in c.fetchall()]

    disponibles = [h for h in todos if h not in ocupados]
    return disponibles

def enviar_correos(nombre, email, servicio, fecha, hora, duracion, descripcion):

    asunto_cliente = "Confirmación de Valoración Técnica 1:1"
    asunto_admin = "Nueva reserva de valoración"

    cuerpo_cliente = f"""
Hola {nombre},

Tu valoración técnica y administrativa ha sido agendada:

Servicio: {servicio}
Fecha: {fecha}
Hora: {hora}
Duración: {duracion}

Recuerda:
Esta sesión corresponde exclusivamente a una asesoría técnica y administrativa.
No constituye representación jurídica ni ejercicio de actividades reservadas a abogados.

Nos vemos pronto.
"""

    cuerpo_admin = f"""
Nueva reserva:

Nombre: {nombre}
Email: {email}

Servicio: {servicio}
Fecha: {fecha}
Hora: {hora}
Duración: {duracion}

Descripción:
{descripcion}
"""

    try:
        servidor = smtplib.SMTP("smtp.gmail.com", 587)
        servidor.starttls()
        servidor.login(EMAIL_REMITENTE, EMAIL_APP_PASSWORD)

        msg_cliente = MIMEMultipart()
        msg_cliente["From"] = EMAIL_REMITENTE
        msg_cliente["To"] = email
        msg_cliente["Subject"] = asunto_cliente
        msg_cliente.attach(MIMEText(cuerpo_cliente, "plain"))
        servidor.send_message(msg_cliente)

        msg_admin = MIMEMultipart()
        msg_admin["From"] = EMAIL_REMITENTE
        msg_admin["To"] = EMAIL_DESTINO_NOTIFICACION
        msg_admin["Subject"] = asunto_admin
        msg_admin.attach(MIMEText(cuerpo_admin, "plain"))
        servidor.send_message(msg_admin)

        servidor.quit()

    except:
        st.error("Error enviando correos. Verifica configuración.")

# ==========================
# DISEÑO LANDING
# ==========================

st.title("Valoración Técnica y Administrativa 1:1")

st.markdown("""
Agenda una conversación estratégica para analizar tu caso desde un enfoque técnico y administrativo.

**Disponibilidad:** Miércoles a Viernes  
**Horario:** 3:00 p.m. a 6:00 p.m.
""")

st.divider()

# ==========================
# FORMULARIO
# ==========================

with st.form("form_booking"):

    nombre = st.text_input("Nombre completo *")
    telefono = st.text_input("Teléfono *")
    email = st.text_input("Correo electrónico *")

    servicio = st.selectbox(
        "Servicio relacionado con tu caso *",
        [
            "Solicitud de Ajustes Razonables",
            "Eliminación de Reportes Negativos",
            "Arquitectura de Derechos de Petición",
            "Otro"
        ]
    )

    duracion = st.radio("Duración", ["10 minutos", "15 minutos"])

    fecha = st.date_input("Selecciona fecha (Miércoles a Viernes) *")

    descripcion = st.text_area("Descripción breve del caso *")

    enviar = st.form_submit_button("Agendar valoración")

# ==========================
# PROCESO DE RESERVA
# ==========================

if enviar:

    if fecha.weekday() not in [2, 3, 4]:
        st.error("Solo disponible miércoles, jueves y viernes.")
    else:
        disponibles = obtener_slots_disponibles(fecha, duracion)

        if not disponibles:
            st.error("No hay horarios disponibles ese día.")
        else:
            hora = st.selectbox("Selecciona hora disponible", disponibles)

            if st.button("Confirmar reserva"):

                c.execute("""
                INSERT INTO reservas
                (nombre, telefono, email, servicio, fecha, hora, duracion, descripcion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    nombre,
                    telefono,
                    email,
                    servicio,
                    fecha.strftime("%Y-%m-%d"),
                    hora,
                    duracion,
                    descripcion
                ))

                conn.commit()

                enviar_correos(nombre, email, servicio, fecha, hora, duracion, descripcion)

                mensaje = f"""
Nueva reserva confirmada

Nombre: {nombre}
Servicio: {servicio}
Fecha: {fecha}
Hora: {hora}
Duración: {duracion}
"""

                mensaje_codificado = urllib.parse.quote(mensaje)
                url_whatsapp = f"https://wa.me/{WHATSAPP_NUMERO}?text={mensaje_codificado}"

                st.success("Reserva confirmada.")
                st.markdown(f"[Abrir WhatsApp para notificar]({url_whatsapp})")
