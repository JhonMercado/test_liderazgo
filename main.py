from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Resultado
import pandas as pd
import io

Base.metadata.create_all(bind=engine)

app = FastAPI()

templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {}
    )




@app.post("/guardar")
def guardar(
        nombre: str = Form(...),
        accion: int = Form(...),
        poder: int = Form(...),
        interaccion: int = Form(...),
        equipo: int = Form(...)
):

    db: Session = SessionLocal()

    existente = db.query(Resultado).filter(
        Resultado.nombre == nombre
    ).first()

    if existente:
        return JSONResponse(
            {
                "mensaje": "Ese nombre ya existe"
            },
            status_code=400
        )

    total = accion + poder + interaccion + equipo

    nuevo = Resultado(
        nombre=nombre,
        conteoacciondinamica=accion,
        conteopoderpersonal=poder,
        conteointeraccionpersonal=interaccion,
        conteotrabajoequipoplanificacion=equipo,
        total=total
    )

    db.add(nuevo)
    db.commit()

    return {
        "mensaje": "Guardado correctamente"
    }

@app.delete("/borrar/{resultado_id}")
def borrar_resultado(resultado_id: int):

    db: Session = SessionLocal()

    resultado = db.query(Resultado).filter(
        Resultado.id == resultado_id
    ).first()

    if not resultado:
        return JSONResponse(
            {"mensaje": "No se encontró ese registro"},
            status_code=404
        )

    db.delete(resultado)
    db.commit()

    return {"mensaje": "Registro eliminado correctamente"}


@app.delete("/borrar-todo")
def borrar_todo():

    db: Session = SessionLocal()

    db.query(Resultado).delete()
    db.commit()

    return {"mensaje": "Todos los registros fueron eliminados"}

@app.get("/resultados", response_class=HTMLResponse)
def resultados(request: Request):
    db = SessionLocal()

    datos = db.query(Resultado).order_by(
        Resultado.total.desc()
    ).all()

    cantidad = len(datos)

    promedio_accion = round(
        sum(x.conteoacciondinamica for x in datos) / cantidad, 2
    ) if cantidad > 0 else 0

    promedio_poder = round(
        sum(x.conteopoderpersonal for x in datos) / cantidad, 2
    ) if cantidad > 0 else 0

    promedio_interaccion = round(
        sum(x.conteointeraccionpersonal for x in datos) / cantidad, 2
    ) if cantidad > 0 else 0

    promedio_equipo = round(
        sum(x.conteotrabajoequipoplanificacion for x in datos) / cantidad, 2
    ) if cantidad > 0 else 0

    return templates.TemplateResponse(
        request,
        "resultados.html",
        {
            "datos": datos,
            "cantidad": cantidad,
            "promedio_accion": promedio_accion,
            "promedio_poder": promedio_poder,
            "promedio_interaccion": promedio_interaccion,
            "promedio_equipo": promedio_equipo
        }
    )

@app.get("/exportar/csv")
def exportar_csv():

    db = SessionLocal()

    datos = db.query(Resultado).all()

    lista = []

    for x in datos:
        lista.append({
            "Nombre": x.nombre,
            "Accion": x.conteoacciondinamica,
            "Poder": x.conteopoderpersonal,
            "Interaccion": x.conteointeraccionpersonal,
            "Equipo": x.conteotrabajoequipoplanificacion,
            "Total": x.total,
            "Fecha": x.fecha
        })

    df = pd.DataFrame(lista)

    output = io.StringIO()

    df.to_csv(output, index=False)

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=resultados.csv"
        }
    )


@app.get("/exportar/json")
def exportar_json():

    db = SessionLocal()

    datos = db.query(Resultado).all()

    lista = []

    for x in datos:
        lista.append({
            "nombre": x.nombre,
            "accion": x.conteoacciondinamica,
            "poder": x.conteopoderpersonal,
            "interaccion": x.conteointeraccionpersonal,
            "equipo": x.conteotrabajoequipoplanificacion,
            "total": x.total,
            "fecha": str(x.fecha)
        })

    return lista


@app.get("/exportar/excel")
def exportar_excel():

    db = SessionLocal()

    datos = db.query(Resultado).all()

    lista = []

    for x in datos:
        lista.append({
            "Nombre": x.nombre,
            "Accion": x.conteoacciondinamica,
            "Poder": x.conteopoderpersonal,
            "Interaccion": x.conteointeraccionpersonal,
            "Equipo": x.conteotrabajoequipoplanificacion,
            "Total": x.total,
            "Fecha": x.fecha
        })

    df = pd.DataFrame(lista)

    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)

    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition":
                "attachment; filename=resultados.xlsx"
        }
    )