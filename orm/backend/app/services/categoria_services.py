from flask import jsonify, request, abort
from sqlalchemy.exc import IntegrityError
from app.models import Categoria, db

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
        abort(409, description="La categoría no se puede guardar o eliminar por un conflicto de datos")

def _validate_description(data):
    if "descripcion" in data and data["descripcion"] is not None and not isinstance(data["descripcion"], str):
        abort(400, description="descripcion debe ser texto")

def categoria_list():
    categorias = db.session.execute(db.select(Categoria)).scalars().all()
    return jsonify([c.to_dict() for c in categorias]), 200

def categoria_detail(categoria_id):
    categoria = db.session.get(Categoria, categoria_id)
    if not categoria:
        abort(404, description="Categoría no encontrada")
    return jsonify(categoria.to_dict()), 200

def categoria_add():
    data = _json_body()
    _validate_description(data)
    nombre = data.get("nombre")
    if not isinstance(nombre, str) or not nombre.strip():
        abort(400, description="El campo nombre es obligatorio")
    nueva_categoria = Categoria(
        categoria_nombre=nombre.strip(),
        descripcion=data.get("descripcion") or ""
    )
    db.session.add(nueva_categoria)
    _commit()
    return jsonify(nueva_categoria.to_dict()), 201

def categoria_update(categoria_id):
    data = _json_body()
    _validate_description(data)
    categoria = db.session.get(Categoria, categoria_id)
    if not categoria:
        abort(404, description="Categoría no encontrada")
    if "nombre" in data:
        if not isinstance(data["nombre"], str) or not data["nombre"].strip():
            abort(400, description="El nombre no puede estar vacío")
        categoria.categoria_nombre = data["nombre"].strip()
    if "descripcion" in data:
        categoria.descripcion = data["descripcion"] or ""
    _commit()
    return jsonify(categoria.to_dict()), 200

def categoria_delete(categoria_id):
    categoria = db.session.get(Categoria, categoria_id)
    if not categoria:
        abort(404, description="Categoría no encontrada")
    db.session.delete(categoria)
    _commit()
    return jsonify({"mensaje": "Categoría eliminada correctamente"}), 200