from flask import jsonify, request, abort
from sqlalchemy.exc import IntegrityError
from app.models import Entrada, Producto, db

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
        abort(409, description="La entrada no se puede guardar por un conflicto de datos")

def _validate_entrada(data, required=False):
    fields = ("entra_producto_id", "entra_cantidad", "entra_factura", "entra_stand", "entra_ubicacion")
    if required:
        for field in fields:
            if field not in data:
                abort(400, description=f"Falta el campo obligatorio: {field}")
    if "entra_producto_id" in data:
        product_id = data["entra_producto_id"]
        if isinstance(product_id, bool) or not isinstance(product_id, int):
            abort(400, description="entra_producto_id debe ser un entero")
        if not db.session.get(Producto, product_id):
            abort(400, description="El producto no existe")
    if "entra_cantidad" in data:
        quantity = data["entra_cantidad"]
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            abort(400, description="entra_cantidad debe ser un entero mayor que cero")
    for field in ("entra_factura", "entra_stand", "entra_ubicacion"):
        if field in data and (not isinstance(data[field], str) or not data[field].strip()):
            abort(400, description=f"{field} no puede estar vacío")

def entrada_list():
    entradas = db.session.execute(db.select(Entrada)).scalars().all()
    return jsonify([e.to_dict() for e in entradas]), 200

def entrada_detail(entrada_id):
    entrada = db.session.get(Entrada, entrada_id)
    if not entrada:
        abort(404, description="Entrada no encontrada")
    return jsonify(entrada.to_dict()), 200

def entrada_add():
    data = _json_body()
    _validate_entrada(data, required=True)
        
    nueva_entrada = Entrada(
        entra_producto_id=data["entra_producto_id"],
        entra_cantidad=data["entra_cantidad"],
        entra_factura=data["entra_factura"],
        entra_stand=data["entra_stand"],
        entra_ubicacion=data["entra_ubicacion"]
    )
    db.session.add(nueva_entrada)
    _commit()
    return jsonify(nueva_entrada.to_dict()), 201

def entrada_update(entrada_id):
    data = _json_body()
    entrada = db.session.get(Entrada, entrada_id)
    if not entrada:
        abort(404, description="Entrada no encontrada")
    _validate_entrada(data)
    entrada.entra_producto_id = data.get("entra_producto_id", entrada.entra_producto_id)
    entrada.entra_cantidad = data.get("entra_cantidad", entrada.entra_cantidad)
    entrada.entra_stand = data.get("entra_stand", entrada.entra_stand)
    entrada.entra_ubicacion = data.get("entra_ubicacion", entrada.entra_ubicacion)
    entrada.entra_factura = data.get("entra_factura", entrada.entra_factura)
    _commit()
    return jsonify(entrada.to_dict()), 200

def entrada_delete(entrada_id):
    entrada = db.session.get(Entrada, entrada_id)
    if not entrada:
        abort(404, description="Entrada no encontrada")
    db.session.delete(entrada)
    _commit()
    return jsonify({"mensaje": "Entrada eliminada correctamente"}), 200