# Clínica Médica Especializada "Salud Integral"

## Objetivo del Proyecto
Diseñar e implementar una solución integrada en Python para automatizar la gestión de citas médicas, analizar ausentismo de pacientes y generar indicadores clave con pandas y matplotlib.

## Estructura del Proyecto

```
mi_proyecto_uapa/
├── data/
├── database/
├── models/
├── services/
├── analytics/
├── tests/
├── .gitignore
├── .env.example
├── README.md
└── requirements.txt
```

## Requisitos
- Python 3.11+ recomendado
- Instalar dependencias desde `requirements.txt`

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
python main.py
```

## Pruebas

```bash
pytest
```

## Descripción de módulos
- `database/connection.py`: Configuración de SQLAlchemy y conexión a SQLite.
- `models/entities.py`: Entidades ORM `Paciente`, `Medico` y `Cita`.
- `services/crud.py`: Lógica de negocio CRUD y carga inicial desde CSV.
- `analytics/engine.py`: KPIs y visualizaciones de ausentismo.

## KPIs generados
- Tasa de ausentismo global
- Porcentaje de ingreso potencial perdido
- Tasa de asistencia
- Tasa de cancelación

## Visualizaciones
- `data/grafico_ausentismo_por_especialidad.png`
- `data/grafico_no_show_por_turno.png`

## Notas
- La base de datos local se crea en `data/clinica.db`.
- `data/*.csv` contiene los datos de ejemplo.
