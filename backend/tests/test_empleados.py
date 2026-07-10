import os
import unittest

os.environ.setdefault("DATABASE_URL", "sqlite:///./test_vacaciones.db")

from fastapi.testclient import TestClient

from app.database.database import Base, engine, SessionLocal
from app.main import app
from app.models import Empleado, Rol


class EmpleadosEndpointTests(unittest.TestCase):
    def setUp(self):
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            db.add(Empleado(nombre="Ana", rol=Rol.EMPLEADO, dias_disponibles=10))
            db.commit()
        finally:
            db.close()

    def tearDown(self):
        Base.metadata.drop_all(bind=engine)

    def test_list_empleados_returns_seeded_empleado(self):
        with TestClient(app) as client:
            response = client.get("/api/empleados")

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload)
        self.assertEqual(payload[0]["nombre"], "Ana")


if __name__ == "__main__":
    unittest.main()
