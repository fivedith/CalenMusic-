import calendar
import os
import sqlite3
import uuid
from datetime import datetime, timedelta
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# --- CONFIGURACIÓN BASE DE DATOS ---
DB_NAME = "musica_eventos.db"
PRECIO_HORA_BASE = 1500.0  # Tarifado base de $1,500/hora


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS eventos 
                          (id TEXT PRIMARY KEY, cliente TEXT, telefono TEXT, fecha TEXT, 
                           hora_inicio TEXT, horas INTEGER, tipo_evento TEXT, paquete TEXT, 
                           costo_horas REAL, gasolina REAL, casetas REAL, precio_paquete REAL, 
                           total REAL, anticipo REAL, saldo REAL, estado TEXT, ubicacion TEXT, notas TEXT)"""
        )

        cursor.execute(
            """CREATE TABLE IF NOT EXISTS paquetes 
                          (nombre TEXT PRIMARY KEY, categoria TEXT, precio_base REAL, descripcion TEXT)"""
        )
        conn.commit()

    df_p = get_df("SELECT * FROM paquetes")
    if df_p.empty:
        paquetes_def = [
            (
                "Música Básico",
                "Fiestas",
                0.0,
                "Audio, música al gusto del cliente y batucada",
            ),
            (
                "Música + Letras Gigantes",
                "Fiestas",
                1000.0,
                "Audio, música, batucada y letras iluminadas",
            ),
            (
                "Baby Shower 1 (Básico)",
                "Baby Shower",
                500.0,
                "Fiesta, audio y premios para dinámicas",
            ),
            (
                "Baby Shower 2 (Completo)",
                "Baby Shower",
                1500.0,
                "Audio, premios, letras y decoración",
            ),
            (
                "Baby Shower 3 (Premium)",
                "Baby Shower",
                2500.0,
                "Audio, premios, letras y decoración VIP",
            ),
            (
                "Revelación de Género",
                "Baby Shower",
                1500.0,
                "Efectos, música y animación para revelación",
            ),
            ("Mariachi", "Especiales", 2500.0, "Servicio de Mariachi"),
            (
                "Renta Audio Pequeño",
                "Renta Audio",
                1500.0,
                "Equipo para hasta 200 personas",
            ),
            (
                "Renta Audio Mediano",
                "Renta Audio",
                3500.0,
                "Equipo para hasta 500 personas",
            ),
            (
                "Renta Audio Grande",
                "Renta Audio",
                7000.0,
                "Equipo masivo para hasta 2000 personas",
            ),
        ]
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.executemany(
                "INSERT INTO paquetes VALUES (?,?,?,?)", paquetes_def
            )
            conn.commit()


def run_query(query, params=()):
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()


def get_df(query, params=()):
    with sqlite3.connect(DB_NAME) as conn:
        return pd.read_sql_query(query, conn, params=params)


# --- FUNCIÓN DE IMPRESIÓN ---
def ejecutar_impresion(html_content):
    unique_id = str(uuid.uuid4())[:8]
    component_script = f"""
    <div id="ticket-{unique_id}" style="display:none;">{html_content}</div>
    <script>
        (function() {{
            var content = document.getElementById('ticket-{unique_id}').innerHTML;
            var win = window.open('', 'PRINT', 'height=600,width=400');
            win.document.write('<html><head><title>Comprobante de Evento</title></head><body>' + content + '</body></html>');
            win.document.close();
            win.focus();
            win.print();
            win.close();
        }})();
    </script>
    """
    components.html(component_script, height=0)


def generar_comprobante_html(ev):
    return f"""
    <div style="font-family: 'Courier New', monospace; width: 280px; padding: 12px; background: #FFFFFF; color: #111111; border: 2px solid #FFD700;">
        <center>
            <h2 style="margin:0; color:#D4AF37; letter-spacing: 1px;">SERVICIOS MUSICALES</h2>
            <p style="font-size:11px; margin:2px 0 0 0; color:#444;">Comprobante de Reservación</p>
        </center>
        <hr style="border: 0; border-top: 2px solid #FFD700; margin: 8px 0;">
        <p style="font-size:11px; line-height: 1.4;">
            <b>Folio:</b> #{ev['id']}<br>
            <b>Cliente:</b> {ev['cliente']}<br>
            <b>Teléfono:</b> {ev['telefono']}<br>
            <b>Fecha Evento:</b> {ev['fecha']}<br>
            <b>Horario:</b> {ev['hora_inicio']} ({ev['horas']} hrs)<br>
            <b>Tipo:</b> {ev['tipo_evento']}<br>
            <b>Lugar:</b> {ev['ubicacion']}
        </p>
        <hr style="border: 0; border-top: 1px dashed #FFD700; margin: 8px 0;">
        <table style="width:100%; font-size:10px;">
            <tr><td>{ev['horas']} hrs x $1,500</td><td align="right">${ev['costo_horas']:,.2f}</td></tr>
            <tr><td>Paquete: {ev['paquete']}</td><td align="right">${ev['precio_paquete']:,.2f}</td></tr>
            {"<tr><td>Traslado (Gasolina)</td><td align='right'>$" + f"{ev['gasolina']:,.2f}</td></tr>" if ev['gasolina'] > 0 else ''}
            {"<tr><td>Casetas</td><td align='right'>$" + f"{ev['casetas']:,.2f}</td></tr>" if ev['casetas'] > 0 else ''}
        </table>
        <hr style="border: 0; border-top: 2px solid #FFD700; margin: 8px 0;">
        <table style="width:100%; font-size:11px;">
            <tr><b>TOTAL:</b> <td align="right"><b>${ev['total']:,.2f}</b></td></tr>
            <tr><b>Anticipo:</b> <td align="right"><b>${ev['anticipo']:,.2f}</b></td></tr>
            <tr style="color:#B22222;"><b>SALDO PENDIENTE:</b> <td align="right"><b>${ev['saldo']:,.2f}</b></td></tr>
        </table>
        <hr style="border: 0; border-top: 1px dashed #ccc; margin: 8px 0;">
        {f'<p style="font-size:10px;"><b>Notas:</b> {ev["notas"]}</p>' if ev['notas'] else ''}
        <center><p style="font-size:10px; margin-top:10px; color:#555;">¡Gracias por agendar con nosotros!</p></center>
    </div>
    """


# --- INICIALIZACIÓN ---
st.set_page_config(
    page_title="Control de Eventos Musicales", layout="wide", page_icon="🎷"
)
init_db()

# --- ESTILOS CSS CON FONDO GRIS SUAVE, NEGRO DE CONTRASTE Y DORADO VIVO ---
st.markdown(
    """
    <style>
        .stApp {
            background-color: #EAECEF !important;
            color: #111111 !important;
        }

        [data-testid="stSidebar"] {
            background-color: #111111 !important;
            border-right: 3px solid #FFD700;
        }
        [data-testid="stSidebar"] * {
            color: #FFFFFF !important;
        }

        h1, h2, h3 {
            color: #111111 !important;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-weight: 800;
            border-bottom: 2px solid #FFD700;
            padding-bottom: 5px;
            margin-bottom: 15px;
        }

        div.stButton > button[kind="primary"] {
            background-color: #FFD700 !important;
            color: #111111 !important;
            border-radius: 6px !important;
            border: 1px solid #D4AF37 !important;
            font-weight: 800 !important;
            box-shadow: 0px 2px 4px rgba(0,0,0,0.15);
        }
        div.stButton > button[kind="primary"]:hover {
            background-color: #FFC107 !important;
            box-shadow: 0px 4px 8px rgba(255, 215, 0, 0.5);
        }

        div.stButton > button[kind="secondary"] {
            border: 1.5px solid #111111 !important;
            color: #111111 !important;
            border-radius: 6px !important;
            background-color: #FFFFFF !important;
            font-weight: 700;
        }
        div.stButton > button[kind="secondary"]:hover {
            background-color: #FFD700 !important;
            border-color: #FFD700 !important;
            color: #111111 !important;
        }

        .stTextInput input, .stNumberInput input, .stSelectbox div[role="combobox"], .stDateInput input, .stTimeInput input {
            background-color: #FFFFFF !important;
            color: #111111 !important;
            border: 1.5px solid #111111 !important;
            border-radius: 6px !important;
        }
        .stTextInput input:focus, .stNumberInput input:focus {
            border-color: #FFD700 !important;
            box-shadow: 0 0 5px rgba(255, 215, 0, 0.6);
        }

        [data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 2px solid #111111;
            padding: 12px;
            border-radius: 8px;
            border-top: 5px solid #FFD700;
            box-shadow: 0 2px 6px rgba(0,0,0,0.06);
        }
        [data-testid="stMetricValue"] {
            color: #111111 !important;
            font-weight: 800;
        }
        [data-testid="stMetricLabel"] {
            color: #444444 !important;
            font-weight: 700;
        }

        .stAlert {
            background-color: #FFFDF0 !important;
            border: 1.5px solid #FFD700 !important;
            color: #222222 !important;
        }

        .stDataFrame {
            background-color: #FFFFFF;
            border: 1.5px solid #111111;
            border-radius: 6px;
        }
    </style>
""",
    unsafe_allow_html=True,
)

if "ticket_a_imprimir" not in st.session_state:
    st.session_state.ticket_a_imprimir = None

if "fecha_seleccionada" not in st.session_state:
    st.session_state.fecha_seleccionada = datetime.now().strftime("%Y-%m-%d")

if "cal_mes" not in st.session_state:
    st.session_state.cal_mes = datetime.now().month
if "cal_anio" not in st.session_state:
    st.session_state.cal_anio = datetime.now().year

# --- NAVEGACIÓN ---
st.sidebar.title("🎷 CONTROL DE EVENTOS")
menu = [
    "📅 Agenda de Eventos",
    "📝 Agendar / Cotizar Evento",
    "📦 Catálogo de Paquetes",
    "📊 Corte de Caja y Saldos",
    "📉 Historial Completo",
    "🛠 Administración",
    "💾 Respaldos",
]
choice = st.sidebar.selectbox("Opciones", menu)

if st.session_state.ticket_a_imprimir:
    ejecutar_impresion(st.session_state.ticket_a_imprimir)
    st.session_state.ticket_a_imprimir = None

# --- 1. AGENDA CON CALENDARIO MENSUAL ---
if choice == "📅 Agenda de Eventos":
    st.header("📅 Calendario Mensual de Eventos")

    c_m, c_y = st.columns(2)

    mes_nombres = [
        "Enero",
        "Febrero",
        "Marzo",
        "Abril",
        "Mayo",
        "Junio",
        "Julio",
        "Agosto",
        "Septiembre",
        "Octubre",
        "Noviembre",
        "Diciembre",
    ]

    with c_m:
        mes_sel = st.selectbox(
            "Seleccionar Mes",
            range(1, 13),
            index=st.session_state.cal_mes - 1,
            format_func=lambda x: mes_nombres[x - 1],
            key="sb_mes_select",
        )
        st.session_state.cal_mes = mes_sel

    with c_y:
        anio_sel = st.number_input(
            "Seleccionar Año",
            min_value=2024,
            max_value=2035,
            value=st.session_state.cal_anio,
            key="ni_anio_select",
        )
        st.session_state.cal_anio = anio_sel

    f_inicio_m = f"{st.session_state.cal_anio:04d}-{st.session_state.cal_mes:02d}-01"
    f_fin_m = f"{st.session_state.cal_anio:04d}-{st.session_state.cal_mes:02d}-31"

    df_mes_events = get_df(
        "SELECT fecha, estado, COUNT(*) as cant FROM eventos WHERE fecha >= ? AND fecha <= ? GROUP BY fecha, estado",
        (f_inicio_m, f_fin_m),
    )

    cal = calendar.monthcalendar(
        st.session_state.cal_anio, st.session_state.cal_mes
    )
    dias_semana = [
        "Lunes",
        "Martes",
        "Miércoles",
        "Jueves",
        "Viernes",
        "Sábado",
        "Domingo",
    ]

    cols_head = st.columns(7)
    for idx, d_nombre in enumerate(dias_semana):
        cols_head[idx].markdown(
            f"<div style='text-align:center; font-weight:bold; background:#111111; color:#FFD700; padding:6px; border-radius:4px;'>{d_nombre}</div>",
            unsafe_allow_html=True,
        )

    for week in cal:
        cols_week = st.columns(7)
        for idx, day in enumerate(week):
            if day == 0:
                cols_week[idx].write("")
            else:
                date_str = f"{st.session_state.cal_anio:04d}-{st.session_state.cal_mes:02d}-{day:02d}"
                evs = df_mes_events[df_mes_events["fecha"] == date_str]

                has_events = not evs.empty
                is_all_cancelled = False
                cant_activos = 0

                if has_events:
                    cant_activos = evs[evs["estado"] != "CANCELADO"][
                        "cant"
                    ].sum()
                    if cant_activos == 0:
                        is_all_cancelled = True

                if has_events:
                    if is_all_cancelled:
                        lbl = f"{day}\n❌"
                    else:
                        lbl = f"{day}\n🎷({cant_activos})"
                else:
                    lbl = f"{day}"

                is_selected = date_str == st.session_state.fecha_seleccionada
                btn_type = "primary" if is_selected else "secondary"

                if cols_week[idx].button(
                    lbl,
                    key=f"cal_btn_{date_str}",
                    type=btn_type,
                    use_container_width=True,
                ):
                    st.session_state.fecha_seleccionada = date_str
                    st.rerun()

    st.write("---")
    st.subheader(
        f"📋 Eventos Programados para el Día: {st.session_state.fecha_seleccionada}"
    )

    df_dia = get_df(
        "SELECT * FROM eventos WHERE fecha = ? ORDER BY hora_inicio ASC",
        (st.session_state.fecha_seleccionada,),
    )

    if not df_dia.empty:
        st.dataframe(
            df_dia[
                [
                    "id",
                    "hora_inicio",
                    "horas",
                    "cliente",
                    "telefono",
                    "tipo_evento",
                    "paquete",
                    "ubicacion",
                    "total",
                    "saldo",
                    "estado",
                    "notas",
                ]
            ],
            use_container_width=True,
        )

        st.markdown("### ⚙️ Gestionar / Cancelar Evento Seleccionado")
        cg1, cg2, cg3 = st.columns(3)

        with cg1:
            ev_sel_id = st.selectbox(
                "Seleccionar Folio de Evento", df_dia["id"], key="sel_ev_dia"
            )
            row_ev = df_dia[df_dia["id"] == ev_sel_id].iloc[0]

        with cg2:
            nuevo_est = st.selectbox(
                "Cambiar Estado",
                ["AGENDADO", "EN CURSO", "FINALIZADO", "LIQUIDADO", "CANCELADO"],
                index=[
                    "AGENDADO",
                    "EN CURSO",
                    "FINALIZADO",
                    "LIQUIDADO",
                    "CANCELADO",
                ].index(
                    row_ev["estado"]
                    if row_ev["estado"]
                    in [
                        "AGENDADO",
                        "EN CURSO",
                        "FINALIZADO",
                        "LIQUIDADO",
                        "CANCELADO",
                    ]
                    else 0
                ),
                key="sel_est_dia",
            )
            if st.button("🔄 Actualizar Estado", type="primary"):
                run_query(
                    "UPDATE eventos SET estado = ? WHERE id = ?",
                    (nuevo_est, ev_sel_id),
                )
                st.success(f"Evento {ev_sel_id} actualizado.")
                st.rerun()

        with cg3:
            motivo_canc = st.text_input(
                "Motivo de Cancelación", key="txt_motivo_canc"
            )
            if st.button("❌ Marcar como Cancelado", type="secondary"):
                nota_act = (
                    f"{row_ev['notas']} | CANCELADO: {motivo_canc}"
                    if motivo_canc
                    else f"{row_ev['notas']} | CANCELADO"
                )
                run_query(
                    "UPDATE eventos SET estado = 'CANCELADO', notas = ? WHERE id = ?",
                    (nota_act, ev_sel_id),
                )
                st.warning(f"Evento {ev_sel_id} marcado como CANCELADO.")
                st.rerun()
    else:
        st.info(
            f"No hay eventos registrados para el {st.session_state.fecha_seleccionada}. Presiona un día marcado en el calendario para ver sus detalles."
        )

# --- 2. AGENDAR / COTIZAR EVENTO ---
elif choice == "📝 Agendar / Cotizar Evento":
    st.header("Cotizador y Agendamiento de Eventos")

    df_paquetes = get_df("SELECT * FROM paquetes")

    with st.form("form_evento"):
        c1, c2, c3 = st.columns(3)
        cliente = c1.text_input("Nombre del Cliente*")
        telefono = c2.text_input("Teléfono / WhatsApp*")
        tipo_ev = c3.selectbox(
            "Tipo de Evento",
            [
                "Fiesta",
                "Festivo",
                "Cumpleaños",
                "Serenata",
                "Mariachi",
                "Sonido / Batucada",
                "Baby Shower",
                "Revelación de Género",
                "Renta de Audio",
                "Otro",
            ],
        )

        c4, c5, c6 = st.columns(3)
        fecha_ev = c4.date_input("Fecha del Evento*", datetime.now())
        hora_inicio = c5.time_input("Hora de Inicio", datetime.now().time())
        horas = c6.number_input("Horas Contratadas", min_value=1, value=3, step=1)

        fecha_str = fecha_ev.strftime("%Y-%m-%d")
        existentes = get_df(
            "SELECT COUNT(*) as total FROM eventos WHERE fecha = ? AND estado != 'CANCELADO'",
            (fecha_str,),
        ).iloc[0]["total"]
        if existentes >= 3:
            st.warning(
                f"⚠️ Ya hay {existentes} eventos agendados activos para el {fecha_str}."
            )

        st.subheader("Paquete y Ubicación")
        c7, c8 = st.columns(2)
        paquete_sel = c7.selectbox("Seleccionar Paquete", df_paquetes["nombre"])
        ubicacion = c8.text_input(
            "Ubicación / Dirección del Evento", "Local / Casa"
        )

        row_paq = df_paquetes[df_paquetes["nombre"] == paquete_sel].iloc[0]
        precio_paq = row_paq["precio_base"]
        st.caption(
            f"Descripción del paquete: {row_paq['descripcion']} | Costo extra paquete: ${precio_paq:,.2f}"
        )

        st.subheader("Gastos de Traslado y Pagos")
        c9, c10, c11 = st.columns(3)
        gasolina = c9.number_input(
            "Gasto de Gasolina (Lugar lejano)", min_value=0.0, value=0.0, step=50.0
        )
        casetas = c10.number_input(
            "Gasto de Casetas", min_value=0.0, value=0.0, step=50.0
        )
        anticipo = c11.number_input(
            "Anticipo Recibido", min_value=0.0, value=500.0, step=100.0
        )

        notas = st.text_input("Notas adicionales")

        costo_hrs = horas * PRECIO_HORA_BASE
        total_cotizacion = costo_hrs + precio_paq + gasolina + casetas
        saldo_pend = total_cotizacion - anticipo

        st.info(
            f"💰 **Desglose:** {horas} hrs (${costo_hrs:,.2f}) + Paquete (${precio_paq:,.2f}) + Traslado (${gasolina + casetas:,.2f}) = **TOTAL: ${total_cotizacion:,.2f}** | **Saldo Pendiente: ${saldo_pend:,.2f}**"
        )

        if st.form_submit_button("✅ Guardar y Generar Comprobante", type="primary"):
            if not cliente or not telefono:
                st.error("Por favor ingresa el nombre y teléfono del cliente.")
            else:
                ev_id = "EV-" + str(uuid.uuid4())[:6].upper()
                ev_dict = {
                    "id": ev_id,
                    "cliente": cliente,
                    "telefono": telefono,
                    "fecha": fecha_str,
                    "hora_inicio": hora_inicio.strftime("%H:%M"),
                    "horas": horas,
                    "tipo_evento": tipo_ev,
                    "paquete": paquete_sel,
                    "costo_horas": costo_hrs,
                    "gasolina": gasolina,
                    "casetas": casetas,
                    "precio_paquete": precio_paq,
                    "total": total_cotizacion,
                    "anticipo": anticipo,
                    "saldo": saldo_pend,
                    "estado": "AGENDADO" if saldo_pend > 0 else "LIQUIDADO",
                    "ubicacion": ubicacion,
                    "notas": notas,
                }

                run_query(
                    "INSERT INTO eventos VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    tuple(ev_dict.values()),
                )

                st.session_state.fecha_seleccionada = fecha_str
                st.session_state.cal_mes = fecha_ev.month
                st.session_state.cal_anio = fecha_ev.year
                st.session_state.ticket_a_imprimir = generar_comprobante_html(
                    ev_dict
                )
                st.success("Evento agendado exitosamente.")
                st.rerun()

# --- 3. CATÁLOGO DE PAQUETES ---
elif choice == "📦 Catálogo de Paquetes":
    st.header("Paquetes y Servicios Disponibles")

    busqueda_paq = st.text_input("🔍 Buscar Paquete (por Nombre o Categoría)")
    query_paq = "SELECT * FROM paquetes"
    params_paq = []

    if busqueda_paq:
        query_paq += " WHERE nombre LIKE ? OR categoria LIKE ?"
        term_p = f"%{busqueda_paq}%"
        params_paq.extend([term_p, term_p])

    df_p = get_df(query_paq, tuple(params_paq))
    st.dataframe(df_p, use_container_width=True)

    if not df_p.empty:
        st.subheader("⚙️ Editar / Eliminar Paquete")
        cp1, cp2 = st.columns(2)

        with cp1:
            paq_sel_name = st.selectbox(
                "Seleccionar Paquete para Editar",
                df_p["nombre"],
                key="sel_paq_edit",
            )
            row_p = df_p[df_p["nombre"] == paq_sel_name].iloc[0]

            nuevo_precio_p = st.number_input(
                "Nuevo Precio Base",
                value=float(row_p["precio_base"]),
                step=100.0,
                key="precio_paq_edit",
            )
            nueva_desc_p = st.text_input(
                "Nueva Descripción",
                value=str(row_p["descripcion"]),
                key="desc_paq_edit",
            )

            if st.button("🔄 Actualizar Paquete", type="primary", key="btn_act_paq"):
                run_query(
                    "UPDATE paquetes SET precio_base = ?, descripcion = ? WHERE nombre = ?",
                    (nuevo_precio_p, nueva_desc_p, paq_sel_name),
                )
                st.success(f"Paquete '{paq_sel_name}' actualizado.")
                st.rerun()

        with cp2:
            st.write("---")
            if st.button("🗑️ Eliminar Paquete", type="secondary", key="btn_del_paq"):
                run_query(
                    "DELETE FROM paquetes WHERE nombre = ?", (paq_sel_name,)
                )
                st.success(f"Paquete '{paq_sel_name}' eliminado.")
                st.rerun()

# --- 4. CORTE DE CAJA ---
elif choice == "📊 Corte de Caja y Saldos":
    st.header("Resumen Financiero y Cobros")

    periodo = st.radio(
        "Ver Eventos por Periodo:",
        ["Hoy", "Esta Semana", "Este Mes", "Todos"],
        horizontal=True,
    )

    hoy = datetime.now()
    if periodo == "Hoy":
        f_inicio = hoy.strftime("%Y-%m-%d")
    elif periodo == "Esta Semana":
        f_inicio = (hoy - timedelta(days=hoy.weekday())).strftime("%Y-%m-%d")
    elif periodo == "Este Mes":
        f_inicio = hoy.strftime("%Y-%m-01")
    else:
        f_inicio = "2000-01-01"

    df_corte = get_df(
        "SELECT * FROM eventos WHERE fecha >= ? AND estado != 'CANCELADO'",
        (f_inicio,),
    )

    if not df_corte.empty and len(df_corte) > 0:
        tot_contratado = df_corte["total"].sum()
        tot_anticipos = df_corte["anticipo"].sum()
        tot_saldos = df_corte["saldo"].sum()

        m1, m2, m3 = st.columns(3)
        m1.metric("Monto Total Agendado", f"${tot_contratado:,.2f}")
        m2.metric("Total Cobrado (Anticipos)", f"${tot_anticipos:,.2f}")
        m3.metric("Por Cobrar (Saldos)", f"${tot_saldos:,.2f}")

        st.subheader("Eventos con Saldo Pendiente por Cobrar")
        df_pendientes = df_corte[df_corte["saldo"] > 0]
        if not df_pendientes.empty:
            st.dataframe(
                df_pendientes[
                    [
                        "id",
                        "fecha",
                        "hora_inicio",
                        "cliente",
                        "telefono",
                        "total",
                        "anticipo",
                        "saldo",
                        "ubicacion",
                    ]
                ],
                use_container_width=True,
            )

            c_id = st.selectbox(
                "Seleccionar Folio de Evento para Liquidar", df_pendientes["id"]
            )
            if st.button("💰 Marcar Saldo como Liquidado", type="primary"):
                run_query(
                    "UPDATE eventos SET anticipo = total, saldo = 0, estado = 'LIQUIDADO' WHERE id = ?",
                    (c_id,),
                )
                st.success(f"Evento {c_id} marcado como liquidado.")
                st.rerun()
        else:
            st.success("Todos los eventos en este periodo están liquidados.")
    else:
        st.info(
            "💡 No hay eventos agendados ni movimientos financieros registrados en el periodo seleccionado."
        )

# --- 5. HISTORIAL COMPLETO ---
elif choice == "📉 Historial Completo":
    st.header("Historial de Eventos")

    busqueda_hist = st.text_input(
        "🔍 Buscar en Historial (por Cliente, Folio, Tipo o Teléfono)"
    )

    query_hist = "SELECT * FROM eventos"
    params_hist = []

    if busqueda_hist:
        query_hist += " WHERE cliente LIKE ? OR id LIKE ? OR telefono LIKE ? OR tipo_evento LIKE ?"
        term_h = f"%{busqueda_hist}%"
        params_hist.extend([term_h, term_h, term_h, term_h])

    query_hist += " ORDER BY fecha DESC"
    df_hist = get_df(query_hist, tuple(params_hist))

    if not df_hist.empty:
        st.dataframe(df_hist, use_container_width=True)

        st.subheader("⚙️ Gestión de Registro en Historial")
        ch1, ch2 = st.columns(2)

        with ch1:
            hist_sel_id = st.selectbox(
                "Seleccionar Folio del Historial",
                df_hist["id"],
                key="sel_hist_mod",
            )
            row_h = df_hist[df_hist["id"] == hist_sel_id].iloc[0]

            nuevo_est_hist = st.selectbox(
                "Actualizar Estado del Registro",
                ["AGENDADO", "EN CURSO", "FINALIZADO", "LIQUIDADO", "CANCELADO"],
                index=[
                    "AGENDADO",
                    "EN CURSO",
                    "FINALIZADO",
                    "LIQUIDADO",
                    "CANCELADO",
                ].index(
                    row_h["estado"]
                    if row_h["estado"]
                    in [
                        "AGENDADO",
                        "EN CURSO",
                        "FINALIZADO",
                        "LIQUIDADO",
                        "CANCELADO",
                    ]
                    else 0
                ),
                key="est_hist",
            )
            nuevas_notas_hist = st.text_input(
                "Modificar Notas / Motivo Cancelación",
                value=str(row_h["notas"]),
                key="notas_hist",
            )

            if st.button(
                "🔄 Actualizar Historial", type="primary", key="btn_act_hist"
            ):
                run_query(
                    "UPDATE eventos SET estado = ?, notas = ? WHERE id = ?",
                    (nuevo_est_hist, nuevas_notas_hist, hist_sel_id),
                )
                st.success(f"Registro {hist_sel_id} actualizado.")
                st.rerun()

        with ch2:
            st.write("---")
            if st.button(
                "🗑️ Eliminar Registro Permanentemente",
                type="secondary",
                key="btn_del_hist",
            ):
                run_query("DELETE FROM eventos WHERE id = ?", (hist_sel_id,))
                st.success(f"Registro {hist_sel_id} eliminado del historial.")
                st.rerun()
    else:
        st.info("No hay eventos ni registros almacenados en el historial.")

# --- 6. ADMIN ---
elif choice == "🛠 Administración":
    st.header("Administrar Paquetes de Servicios")

    with st.form("form_paq"):
        c1, c2, c3 = st.columns(3)
        nombre_p = c1.text_input("Nombre del Paquete")
        cat_p = c2.selectbox(
            "Categoría",
            ["Fiestas", "Baby Shower", "Renta Audio", "Especiales", "Otros"],
        )
        precio_p = c3.number_input(
            "Costo Adicional del Paquete", min_value=0.0, step=100.0
        )
        desc_p = st.text_input("¿Qué incluye este paquete?")

        if st.form_submit_button("Guardar Paquete", type="primary"):
            run_query(
                "INSERT OR REPLACE INTO paquetes VALUES (?,?,?,?)",
                (nombre_p, cat_p, precio_p, desc_p),
            )
            st.success("Paquete actualizado correctamente.")
            st.rerun()

# --- 7. RESPALDOS ---
elif choice == "💾 Respaldos":
    st.header("Respaldos de Información")
    if os.path.exists(DB_NAME):
        with open(DB_NAME, "rb") as f:
            st.download_button(
                "📥 Descargar Base de Datos",
                f,
                f"Backup_Eventos_{datetime.now().strftime('%Y%m%d')}.db",
            )

    file_up = st.file_uploader("Restaurar Base de Datos", type=["db"])
    if file_up and st.button("🚀 Restaurar", type="primary"):
        with open(DB_NAME, "wb") as f:
            f.write(file_up.getbuffer())
        st.success("Restaurado correctamente.")
        st.rerun()