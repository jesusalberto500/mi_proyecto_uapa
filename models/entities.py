from datetime import datetime
from sqlalchemy import ForeignKey, String, Float, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.connection import Base

class Paciente(Base):
    __tablename__ = "pacientes"
    id_paciente: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    telefono: Mapped[str] = mapped_column(String(20), nullable=True)
    historial_clinico: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    citas: Mapped[list["Cita"]] = relationship(back_populates="paciente", cascade="all, delete-orphan")

class Medico(Base):
    __tablename__ = "medicos"
    id_medico: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    especialidad: Mapped[str] = mapped_column(String(50), nullable=False)
    costo_consulta: Mapped[float] = mapped_column(Float, nullable=False)
    citas: Mapped[list["Cita"]] = relationship(back_populates="medico", cascade="all, delete-orphan")

class Cita(Base):
    __tablename__ = "citas"
    __table_args__ = (CheckConstraint("estado IN ('Asistió', 'No Asistió', 'Cancelada')", name="check_estado"),)
    id_cita: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    id_paciente: Mapped[int] = mapped_column(ForeignKey("pacientes.id_paciente"), nullable=False)
    id_medico: Mapped[int] = mapped_column(ForeignKey("medicos.id_medico"), nullable=False)
    fecha_hora: Mapped[datetime] = mapped_column(nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="Asistió", nullable=False)
    paciente: Mapped["Paciente"] = relationship(back_populates="citas")
    medico: Mapped["Medico"] = relationship(back_populates="citas")
