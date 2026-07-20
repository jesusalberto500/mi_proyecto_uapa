import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from sqlalchemy import select, func
from database.connection import engine, Base, SessionLocal
from models.entities import Paciente, Medico, Cita
from services.crud import ClinicaService
from analytics.engine import ClinicaAnalytics

class ClinicaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Clínica Salud Integral")
        self.geometry("900x620")
        self.resizable(False, False)

        Base.metadata.create_all(engine)
        self.service = ClinicaService()
        self.analytics = ClinicaAnalytics()
        self.data_dir = Path(__file__).resolve().parent / "data"
        self.seed_initial_data()
        self.create_widgets()
        self.refresh_dashboard()

    def seed_initial_data(self):
        with SessionLocal() as session:
            with session.begin():
                self.service.seed_database_from_csv(
                    session,
                    str(self.data_dir / "medicos.csv"),
                    str(self.data_dir / "pacientes.csv"),
                    str(self.data_dir / "citas.csv"),
                )

    def create_widgets(self):
        frame_top = ttk.LabelFrame(self, text="Registro de Pacientes")
        frame_top.place(x=20, y=20, width=420, height=240)

        ttk.Label(frame_top, text="Nombre:").place(x=20, y=20)
        self.nombre_var = tk.StringVar()
        ttk.Entry(frame_top, textvariable=self.nombre_var, width=40).place(x=100, y=20)

        ttk.Label(frame_top, text="Teléfono:").place(x=20, y=60)
        self.telefono_var = tk.StringVar()
        ttk.Entry(frame_top, textvariable=self.telefono_var, width=40).place(x=100, y=60)

        ttk.Label(frame_top, text="Historial clínico:").place(x=20, y=100)
        self.historial_var = tk.StringVar()
        ttk.Entry(frame_top, textvariable=self.historial_var, width=40).place(x=140, y=100)

        ttk.Button(frame_top, text="Registrar paciente", command=self.registrar_paciente).place(x=140, y=150)

        frame_middle = ttk.LabelFrame(self, text="Dashboard de Indicadores")
        frame_middle.place(x=460, y=20, width=420, height=240)

        self.label_total_pacientes = ttk.Label(frame_middle, text="Pacientes: 0")
        self.label_total_pacientes.place(x=20, y=20)

        self.label_total_medicos = ttk.Label(frame_middle, text="Médicos: 0")
        self.label_total_medicos.place(x=20, y=60)

        self.label_total_citas = ttk.Label(frame_middle, text="Citas: 0")
        self.label_total_citas.place(x=20, y=100)

        self.label_ultima_analitica = ttk.Label(frame_middle, text="Última analítica: --")
        self.label_ultima_analitica.place(x=20, y=140)

        frame_bottom = ttk.LabelFrame(self, text="Análisis de Ausentismo")
        frame_bottom.place(x=20, y=280, width=860, height=300)

        self.output_text = tk.Text(frame_bottom, width=102, height=12, state="disabled")
        self.output_text.place(x=10, y=10)

        ttk.Button(self, text="Ejecutar análisis", command=self.ejecutar_analitica).place(x=300, y=540)
        ttk.Button(self, text="Actualizar datos", command=self.refresh_dashboard).place(x=460, y=540)
        ttk.Button(self, text="Abrir carpeta data", command=self.abrir_carpeta_data).place(x=620, y=540)

    def registrar_paciente(self):
        nombre = self.nombre_var.get().strip()
        telefono = self.telefono_var.get().strip()
        historial = self.historial_var.get().strip()

        if not nombre or not historial:
            messagebox.showwarning("Advertencia", "El nombre y el historial clínico son obligatorios.")
            return

        try:
            with SessionLocal() as session:
                with session.begin():
                    self.service.registrar_paciente(session, nombre, telefono, historial)
            messagebox.showinfo("Éxito", "Paciente registrado correctamente.")
            self.nombre_var.set("")
            self.telefono_var.set("")
            self.historial_var.set("")
            self.refresh_dashboard()
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo registrar el paciente.\n{exc}")

    def ejecutar_analitica(self):
        metrics = self.analytics.procesar_analitica()
        if not metrics:
            self.set_output_text("No hay datos suficientes para analizar.")
            self.label_ultima_analitica.config(text="Última analítica: datos insuficientes")
            return

        texto = [
            f"Tasa de ausentismo global: {metrics['tasa_ausentismo_global']} %",
            f"Pérdida de ingresos por no-show: RD$ {metrics['perdida_no_show']}",
            f"Ingreso total potencial: RD$ {metrics['ingreso_total']}",
            f"Ingreso real: RD$ {metrics['ingreso_real']}",
            f"Porcentaje ingreso perdido: {metrics['porcentaje_perdida_ingresos']} %",
            f"Porcentaje de asistencia: {metrics['porcentaje_asistencia']} %",
            f"Porcentaje de cancelaciones: {metrics['porcentaje_canceladas']} %",
            "\nNo-show por especialidad:",
        ]
        for name, value in metrics['no_show_por_especialidad'].items():
            texto.append(f"  - {name}: {value} %")
        texto.append("\nNo-show por turno:")
        for name, value in metrics['no_show_por_turno'].items():
            texto.append(f"  - {name}: {value} %")

        self.set_output_text("\n".join(texto))
        self.label_ultima_analitica.config(text="Última analítica: ejecutada correctamente")

    def set_output_text(self, text):
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, text)
        self.output_text.configure(state="disabled")

    def abrir_carpeta_data(self):
        try:
            import subprocess
            subprocess.Popen(["explorer", str(self.data_dir)])
        except Exception:
            messagebox.showerror("Error", "No se pudo abrir la carpeta de datos.")

    def refresh_dashboard(self):
        with SessionLocal() as session:
            total_pacientes = session.scalar(select(func.count(Paciente.id_paciente))) or 0
            total_medicos = session.scalar(select(func.count(Medico.id_medico))) or 0
            total_citas = session.scalar(select(func.count(Cita.id_cita))) or 0

        self.label_total_pacientes.config(text=f"Pacientes: {total_pacientes}")
        self.label_total_medicos.config(text=f"Médicos: {total_medicos}")
        self.label_total_citas.config(text=f"Citas: {total_citas}")
