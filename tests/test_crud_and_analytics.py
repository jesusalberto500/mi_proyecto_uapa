from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.connection import Base
from services.crud import ClinicaService
from analytics.engine import ClinicaAnalytics

TEST_DB = Path(__file__).resolve().parent.parent / "data" / "clinica_test.db"
TEST_ENGINE = create_engine(f"sqlite:///{TEST_DB}", echo=False, future=True)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE, future=True)


def setup_module(module):
    Base.metadata.create_all(TEST_ENGINE)


def teardown_module(module):
    if TEST_DB.exists():
        TEST_DB.unlink()


def test_seed_and_analytics():
    service = ClinicaService()
    analytics = ClinicaAnalytics(engine=TEST_ENGINE, output_dir=Path(__file__).resolve().parent.parent / "data")

    with TestSessionLocal() as session:
        with session.begin():
            service.seed_database_from_csv(
                session,
                str(Path(__file__).resolve().parent.parent / "data" / "medicos.csv"),
                str(Path(__file__).resolve().parent.parent / "data" / "pacientes.csv"),
                str(Path(__file__).resolve().parent.parent / "data" / "citas.csv"),
            )

    metrics = analytics.procesar_analitica()

    assert metrics["tasa_ausentismo_global"] >= 0
    assert metrics["porcentaje_perdida_ingresos"] >= 0
    assert metrics["ingreso_total"] >= metrics["ingreso_real"]
    assert len(metrics["no_show_por_especialidad"]) > 0
    assert len(metrics["no_show_por_turno"]) > 0
