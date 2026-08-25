import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session
from jinja2 import ChoiceLoader, FileSystemLoader

import db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.secret_key = "cambia-esta-clave-por-una-segura"  # necesario para usar sesiones

# index.html vive en la raíz del proyecto (no en templates/), así que le
# agregamos esa ruta como fuente adicional de templates para que
# render_template("index.html") lo siga encontrando.
app.jinja_loader = ChoiceLoader([
    FileSystemLoader(os.path.join(BASE_DIR, "templates")),
    FileSystemLoader(BASE_DIR),
])

db.init_db()


def login_requerido(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if not session.get("usuario"):
            return redirect(url_for("login"))
        return vista(*args, **kwargs)
    return envoltura


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        correo = request.form.get("correo", "").strip()
        password = request.form.get("password", "").strip()

        # Solo el usuario debe ser "admin". Correo y contraseña se aceptan
        # con cualquier valor, siempre que no estén vacíos.
        if usuario.lower() == "admin" and correo and password:
            session["usuario"] = usuario
            return redirect(url_for("admin"))

        return render_template("login.html", error="Usuario, correo o contraseña inválidos.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect(url_for("login"))


@app.route("/admn")
@login_requerido
def admin():
    return render_template("admn.html")


@app.route("/pacientes")
@login_requerido
def pacientes():
    return render_template("pacientes.html", pacientes=db.listar_pacientes())


@app.route("/pacientes/nuevo", methods=["POST"])
@login_requerido
def nuevo_paciente():
    nombre = request.form.get("nombre", "").strip()
    apellido = request.form.get("apellido", "").strip()
    fecha_nacimiento = request.form.get("fechaNacimiento", "").strip()
    sexo = request.form.get("sexo", "").strip()

    if nombre and apellido:
        db.crear_paciente(nombre, apellido, fecha_nacimiento, sexo)

    return redirect(url_for("pacientes"))


@app.route("/citas")
@login_requerido
def citas():
    return render_template(
        "citas.html",
        citas=db.listar_citas(),
        pacientes=db.listar_pacientes(),
        profesionales=db.listar_profesionales(),
    )


@app.route("/citas/nueva", methods=["POST"])
@login_requerido
def nueva_cita():
    fecha = request.form.get("fecha", "").strip()
    hora = request.form.get("hora", "").strip()
    paciente_id = request.form.get("paciente_id", "").strip()
    profesional_id = request.form.get("profesional_id", "").strip()

    if fecha and hora and paciente_id and profesional_id:
        db.crear_cita(fecha, hora, paciente_id, profesional_id)

    return redirect(url_for("citas"))


@app.route("/tratamientos")
@login_requerido
def tratamientos():
    return render_template("tratamientos.html", tratamientos=db.listar_tratamientos())


@app.route("/tratamientos/nuevo", methods=["POST"])
@login_requerido
def nuevo_tratamiento():
    fecha_asignacion = request.form.get("fecha_asignacion", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    fecha_inicio = request.form.get("fecha_inicio", "").strip()
    fecha_fin = request.form.get("fecha_fin", "").strip()

    if fecha_asignacion and descripcion and fecha_inicio:
        db.crear_tratamiento(fecha_asignacion, descripcion, fecha_inicio, fecha_fin)

    return redirect(url_for("tratamientos"))


@app.route("/profesionales")
@login_requerido
def profesionales():
    return render_template("profesionales.html", profesionales=db.listar_profesionales())


@app.route("/profesionales/nuevo", methods=["POST"])
@login_requerido
def nuevo_profesional():
    nombre = request.form.get("nombre", "").strip()
    apellido = request.form.get("apellido", "").strip()
    especialidad = request.form.get("especialidad", "").strip()

    if nombre and apellido:
        db.crear_profesional(nombre, apellido, especialidad)

    return redirect(url_for("profesionales"))


if __name__ == "__main__":
    app.run(debug=True)
