from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from sqlalchemy import select, func
from database.connection import engine, Base, SessionLocal
from models.entities import Paciente, Medico, Cita
from services.crud import ClinicaService
from analytics.engine import ClinicaAnalytics


def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config['SECRET_KEY'] = 'salud-integral-secret-2026'
    data_dir = Path(__file__).resolve().parent / 'data'
    Base.metadata.create_all(engine)
    service = ClinicaService()
    analytics = ClinicaAnalytics()

    with SessionLocal() as session:
        with session.begin():
            service.seed_database_from_csv(
                session,
                str(data_dir / 'medicos.csv'),
                str(data_dir / 'pacientes.csv'),
                str(data_dir / 'citas.csv'),
            )

    def get_counts():
        with SessionLocal() as session:
            return {
                'pacientes': session.scalar(select(func.count(Paciente.id_paciente))) or 0,
                'medicos': session.scalar(select(func.count(Medico.id_medico))) or 0,
                'citas': session.scalar(select(func.count(Cita.id_cita))) or 0,
            }

    def get_data():
        with SessionLocal() as session:
            pacientes = service.obtener_pacientes(session)
            medicos = service.obtener_medicos(session)
            citas = service.obtener_citas(session)
        return pacientes, medicos, citas

    @app.route('/', methods=['GET', 'POST'])
    def index():
        if request.method == 'POST':
            action = request.form.get('action')
            try:
                if action == 'patient':
                    nombre = request.form.get('nombre', '').strip()
                    telefono = request.form.get('telefono', '').strip()
                    historial = request.form.get('historial', '').strip()
                    if not nombre or not historial:
                        raise ValueError('Nombre e historial clínico son obligatorios.')
                    with SessionLocal() as session:
                        with session.begin():
                            service.registrar_paciente(session, nombre, telefono, historial)
                    flash('Paciente registrado correctamente.', 'success')
                elif action == 'cita':
                    paciente_id = int(request.form.get('paciente_id', 0))
                    medico_id = int(request.form.get('medico_id', 0))
                    fecha_hora_raw = request.form.get('fecha_hora', '').strip()
                    estado = request.form.get('estado', 'Asistió')
                    if not fecha_hora_raw:
                        raise ValueError('La fecha y hora de la cita son obligatorias.')
                    fecha_hora = datetime.fromisoformat(fecha_hora_raw)
                    with SessionLocal() as session:
                        with session.begin():
                            service.registrar_cita(session, paciente_id, medico_id, fecha_hora, estado)
                    flash('Cita registrada correctamente.', 'success')
                elif action == 'actualizar_estado':
                    cita_id = int(request.form.get('cita_id', 0))
                    nuevo_estado = request.form.get('nuevo_estado', '').strip()
                    if not cita_id or not nuevo_estado:
                        raise ValueError('Cita y estado son obligatorios.')
                    with SessionLocal() as session:
                        with session.begin():
                            service.actualizar_estado_cita(session, cita_id, nuevo_estado)
                    flash('Estado de la cita actualizado correctamente.', 'success')
                else:
                    flash('Acción no reconocida.', 'warning')
                return redirect(url_for('index'))
            except Exception as exc:
                flash(f'Error: {exc}', 'danger')
                return redirect(url_for('index'))

        counts = get_counts()
        metrics = analytics.procesar_analitica()
        pacientes, medicos, citas = get_data()
        return render_template('index.html', counts=counts, metrics=metrics, pacientes=pacientes, medicos=medicos, citas=citas)

    @app.route('/grafico/<path:filename>')
    def grafico(filename):
        return send_from_directory(data_dir, filename)

    return app
