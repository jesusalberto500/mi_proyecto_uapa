import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sqlalchemy import select
from database.connection import engine as default_engine
from models.entities import Cita, Medico, Paciente

class ClinicaAnalytics:
    def __init__(self, engine=None, output_dir=None):
        self.engine = engine or default_engine
        self.output_dir = Path(output_dir) if output_dir else Path(__file__).resolve().parent.parent / "data"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def procesar_analitica(self):
        with self.engine.connect() as conn:
            df_citas = pd.read_sql_query(select(Cita), conn)
            df_medicos = pd.read_sql_query(select(Medico), conn)
            df_pacientes = pd.read_sql_query(select(Paciente), conn)

        if df_citas.empty:
            print("No hay citas registradas para analizar.")
            return {}

        df = df_citas.merge(df_medicos, on='id_medico').merge(df_pacientes, on='id_paciente')
        df['fecha_hora'] = pd.to_datetime(df['fecha_hora'])
        df['dia_semana'] = df['fecha_hora'].dt.day_name()
        df['hora'] = df['fecha_hora'].dt.hour

        df['ingreso_potencial'] = df['costo_consulta']
        df['ingreso_real'] = np.where(df['estado'] == 'Asistió', df['costo_consulta'], 0.0)
        df['perdida_no_show'] = np.where(df['estado'] == 'No Asistió', df['costo_consulta'], 0.0)

        total = len(df)
        tasa_ausentismo = df['estado'].eq('No Asistió').mean() * 100
        ingreso_total = df['ingreso_potencial'].sum()
        ingreso_real = df['ingreso_real'].sum()
        perdida_no_show = df['perdida_no_show'].sum()
        porcentaje_perdida_ingresos = (perdida_no_show / ingreso_total * 100) if ingreso_total > 0 else 0.0
        porcentaje_canceladas = df['estado'].eq('Cancelada').mean() * 100
        porcentaje_asistencia = df['estado'].eq('Asistió').mean() * 100

        kpis_por_especialidad = (
            df.groupby('especialidad')['estado']
            .apply(lambda x: x.eq('No Asistió').mean() * 100)
            .sort_values(ascending=False)
        )

        no_show_por_dia = (
            df.groupby(['dia_semana', df['fecha_hora'].dt.dayofweek])['estado']
            .apply(lambda x: x.eq('No Asistió').mean() * 100)
            .reset_index(level=1, drop=True)
            .sort_index(key=lambda s: s.map({
                'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3,
                'Friday': 4, 'Saturday': 5, 'Sunday': 6,
                'lunes': 0, 'martes': 1, 'miércoles': 2, 'jueves': 3,
                'viernes': 4, 'sábado': 5, 'domingo': 6
            }))
        )

        turno_labels = ['Madrugada', 'Mañana', 'Tarde', 'Noche', 'Noche tarde']
        df['turno'] = pd.cut(df['hora'], bins=[0, 6, 12, 17, 21, 24], labels=turno_labels, right=False, include_lowest=True)
        no_show_por_turno = (
            df.groupby('turno')['estado']
            .apply(lambda x: x.eq('No Asistió').mean() * 100)
            .sort_values(ascending=False)
        )

        print(f"\nTasa de Ausentismo global: {tasa_ausentismo:.2f}%")
        print(f"Porcentaje de ingreso potencial perdido: {porcentaje_perdida_ingresos:.2f}%")
        print(f"Tasa de asistencia: {porcentaje_asistencia:.2f}%")
        print(f"Tasa de cancelaciones: {porcentaje_canceladas:.2f}%")

        ax = kpis_por_especialidad.plot(kind='bar', color='#4682B4', figsize=(10, 5))
        ax.set_title('Tasa de No-show por Especialidad')
        ax.set_ylabel('No-show (%)')
        ax.set_xlabel('Especialidad')
        plt.tight_layout()
        plt.savefig(self.output_dir / 'grafico_ausentismo_por_especialidad.png')
        plt.close()

        ax = no_show_por_turno.plot(kind='bar', color='#E16B6B', figsize=(10, 5))
        ax.set_title('Tasa de No-show por Turno')
        ax.set_ylabel('No-show (%)')
        ax.set_xlabel('Turno')
        plt.tight_layout()
        plt.savefig(self.output_dir / 'grafico_no_show_por_turno.png')
        plt.close()

        metrics = {
            'tasa_ausentismo_global': float(round(tasa_ausentismo, 2)),
            'porcentaje_perdida_ingresos': float(round(porcentaje_perdida_ingresos, 2)),
            'ingreso_total': float(round(ingreso_total, 2)),
            'ingreso_real': float(round(ingreso_real, 2)),
            'perdida_no_show': float(round(perdida_no_show, 2)),
            'porcentaje_asistencia': float(round(porcentaje_asistencia, 2)),
            'porcentaje_canceladas': float(round(porcentaje_canceladas, 2)),
            'no_show_por_especialidad': {k: float(round(v, 2)) for k, v in kpis_por_especialidad.items()},
            'no_show_por_dia': {k: float(round(v, 2)) for k, v in no_show_por_dia.items()},
            'no_show_por_turno': {k: float(round(v, 2)) for k, v in no_show_por_turno.items()},
        }

        return metrics
