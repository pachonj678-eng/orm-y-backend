import math
from flask import jsonify, request, abort
from sqlalchemy.exc import IntegrityError
from app.models import Producto, Categoria, db

def _json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, description="El cuerpo debe ser un objeto JSON")
    return data

def _commit():
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        abort(409, description="El producto no se puede guardar o eliminar por un conflicto de datos")

def _validate_product(data, required=False):
    required_fields = ("nombre", "precio", "categoria_id", "stock_min")
    if required:
        for field in required_fields:
            if field not in data:
                abort(400, description=f"Falta el campo obligatorio: {field}")
    if "nombre" in data and (
        not isinstance(data["nombre"], str) or not data["nombre"].strip()
    ):
        abort(400, description="El nombre no puede estar vacío")
    if "precio" in data:
        try:
            if isinstance(data["precio"], bool) or not math.isfinite(float(data["precio"])) or float(data["precio"]) <= 0:
                raise ValueError
        except (TypeError, ValueError):
            abort(400, description="El precio debe ser un número mayor que cero")
    if "descripcion" in data and data["descripcion"] is not None and not isinstance(data["descripcion"], str):
        abort(400, description="descripcion debe ser texto")
    if "stock_min" in data:
        if isinstance(data["stock_min"], bool) or not isinstance(data["stock_min"], int) or data["stock_min"] < 0:
            abort(400, description="stock_min debe ser un entero no negativo")
    if "categoria_id" in data:
        if isinstance(data["categoria_id"], bool) or not isinstance(data["categoria_id"], int):
            abort(400, description="categoria_id debe ser un entero")
        if not db.session.get(Categoria, data["categoria_id"]):
            abort(400, description="La categoría no existe")
    if "disponible" in data and not isinstance(data["disponible"], bool):
        abort(400, description="disponible debe ser booleano")

def product_list():
    productos = db.session.execute(db.select(Producto)).scalars().all()
    return jsonify([p.to_dict() for p in productos]), 200

def product_detail(producto_id):
    producto = db.session.get(Producto, producto_id)
    if not producto:
        abort(404, description="Producto no encontrado")
    return jsonify(producto.to_dict()), 200

def product_add():
    data = _json_body()
    _validate_product(data, required=True)
        
    nuevo_producto = Producto(
        nombre=data["nombre"].strip(),
        descripcion=data.get("descripcion"),
        precio=data["precio"],
        stock_min=data["stock_min"],
        categoria_id=data["categoria_id"],
        disponible=data.get("disponible", True)
    )
    db.session.add(nuevo_producto)
    _commit()
    return jsonify(nuevo_producto.to_dict()), 201

def product_update(producto_id):
    data = _json_body()
    producto = db.session.get(Producto, producto_id)
    if not producto:
        abort(404, description="Producto no encontrado")

    _validate_product(data)
        
    producto.nombre = data.get("nombre", producto.nombre).strip()
    producto.descripcion = data.get("descripcion", producto.descripcion)
    producto.precio = data.get("precio", producto.precio)
    producto.stock_min = data.get("stock_min", producto.stock_min)
    producto.disponible = data.get("disponible", producto.disponible)
    
    if "categoria_id" in data:
        producto.categoria_id = data["categoria_id"]
        
    _commit()
    return jsonify(producto.to_dict()), 200

def product_delete(producto_id):
    producto = db.session.get(Producto, producto_id)
    if not producto:
        abort(404, description="Producto no encontrado")
    db.session.delete(producto)
    _commit()
    return jsonify({"mensaje": "Producto eliminado exitosamente"}), 200