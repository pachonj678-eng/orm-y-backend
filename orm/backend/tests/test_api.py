import unittest

from main import create_app
from app.models import db


class InventoryApiTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
        })
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def test_create_and_update_product(self):
        category_response = self.client.post(
            "/categorias",
            json={"nombre": "Electrónica", "descripcion": "Dispositivos"},
        )
        self.assertEqual(category_response.status_code, 201)
        category_id = category_response.get_json()["id"]

        product_response = self.client.post(
            "/products",
            json={
                "nombre": "Teclado",
                "precio": 99.9,
                "stock_min": 2,
                "categoria_id": category_id,
            },
        )
        self.assertEqual(product_response.status_code, 201)
        product_id = product_response.get_json()["id"]

        update_response = self.client.put(
            f"/products/{product_id}",
            json={"precio": 109.9},
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(update_response.get_json()["nombre"], "Teclado")
        self.assertEqual(update_response.get_json()["precio"], 109.9)

    def test_create_entry_uses_guide_payload_and_response_shape(self):
        category = self.client.post("/categorias", json={"nombre": "Hogar"}).get_json()
        product = self.client.post(
            "/products",
            json={
                "nombre": "Lámpara",
                "precio": 20,
                "stock_min": 1,
                "categoria_id": category["id"],
            },
        ).get_json()

        response = self.client.post(
            "/entradas",
            json={
                "entra_producto_id": product["id"],
                "entra_cantidad": 5,
                "entra_factura": "FAC-10",
                "entra_stand": "A1",
                "entra_ubicacion": "Bodega",
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["producto_id"], product["id"])
        self.assertEqual(response.get_json()["cantidad"], 5)

    def test_invalid_product_and_duplicate_category_return_json_errors(self):
        invalid_product = self.client.post(
            "/products",
            json={"nombre": "Sin precio", "precio": 0, "stock_min": 0, "categoria_id": 1},
        )
        self.assertEqual(invalid_product.status_code, 400)
        self.assertIn("mensaje", invalid_product.get_json())

        self.client.post("/categorias", json={"nombre": "Única"})
        duplicate = self.client.post("/categorias", json={"nombre": "Única"})
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(duplicate.mimetype, "application/json")


if __name__ == "__main__":
    unittest.main()
