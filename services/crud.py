import csv
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload
from models.entities import Paciente, Medico, Cita

class ClinicaService:
    def __init__(self):
        self.estados_validos = ("Asistió", "No Asistió", "Cancelada")

    def registrar_paciente(self, session: Session, nombre: str, telefono: str, historial_clinico: str) -> Paciente:
        if not nombre or not historial_clinico:
            raise ValueError("Campos obligatorios vacíos.")
        paciente = Paciente(nombre=nombre, telefono=telefono, historial_clinico=historial_clinico)
        session.add(paciente)
        return paciente

    def registrar_cita(self, session: Session, id_paciente: int, id_medico: int, fecha_hora: datetime, estado: str = "Asistió") -> Cita:
        if estado not in self.estados_validos:
            raise ValueError("Estado inválido.")
        paciente = session.scalar(select(Paciente).where(Paciente.id_paciente == id_paciente))
        medico = session.scalar(select(Medico).where(Medico.id_medico == id_medico))
        if not paciente:
            raise ValueError("Paciente no encontrado.")
        if not medico:
            raise ValueError("Médico no encontrado.")
        cita = Cita(id_paciente=id_paciente, id_medico=id_medico, fecha_hora=fecha_hora, estado=estado)
        session.add(cita)
        return cita

    def obtener_medicos(self, session: Session) -> list[Medico]:
        return list(session.scalars(select(Medico).order_by(Medico.nombre)).all())

    def obtener_pacientes(self, session: Session) -> list[Paciente]:
        return list(session.scalars(select(Paciente).order_by(Paciente.nombre)).all())

    def obtener_citas(self, session: Session) -> list[Cita]:
        return list(
            session.scalars(
                select(Cita)
                .options(selectinload(Cita.paciente), selectinload(Cita.medico))
                .order_by(Cita.fecha_hora.desc())
            ).all()
        )

    def actualizar_estado_cita(self, session: Session, id_cita: int, nuevo_estado: str) -> Cita:
        if nuevo_estado not in self.estados_validos:
            raise ValueError("Estado inválido.")
        cita = session.scalar(select(Cita).where(Cita.id_cita == id_cita))
        if cita:
            cita.estado = nuevo_estado
        return cita

    def eliminar_cita(self, session: Session, id_cita: int) -> bool:
        cita = session.scalar(select(Cita).where(Cita.id_cita == id_cita))
        if cita:
            session.delete(cita)
            return True
        return False

    def seed_database_from_csv(self, session: Session, medicos_csv: str, pacientes_csv: str, citas_csv: str):
        if session.scalar(select(func.count(Medico.id_medico))) > 0:
            return
        with open(medicos_csv, mode='r', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                session.add(Medico(id_medico=int(r['id_medico']), nombre=r['nombre'], especialidad=r['especialidad'], costo_consulta=float(r['costo_consulta'])))
        with open(pacientes_csv, mode='r', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                session.add(Paciente(id_paciente=int(r['id_paciente']), nombre=r['nombre'], telefono=r['telefono'], historial_clinico=r['historial_clinico']))
        with open(citas_csv, mode='r', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                session.add(Cita(id_cita=int(r['id_cita']), id_paciente=int(r['id_paciente']), id_medico=int(r['id_medico']), fecha_hora=datetime.strptime(r['fecha_hora'], '%Y-%m-%d %H:%M:%S'), estado=r['estado']))
