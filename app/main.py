from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi.staticfiles import StaticFiles

from app.database import get_db
from app.schemas import OrdenCreate, ProcesoUpdate, FacturaUpdate
from app.pdf_generator import generar_pdf_orden

app = FastAPI(title="Ordenes Grabados API", description="API para gestionar órdenes de grabados", version="1.0.0")

app.mount("/static", StaticFiles(directory="frontend"), name="static")
app.mount("/pdf_generados", StaticFiles(directory="pdf_generados"), name="pdf_generados")

@app.get("/")
def servir_frontend():
    return FileResponse("frontend/index.html")

@app.get("/probar_conexion")
def probar_conexion(db: Session = Depends(get_db)):
    resultado = db.execute(text("SELECT current_database();")).scalar()
    return {"mensaje": f"Conexión exitosa a la base de datos: {resultado}"}


# 1. CREAR ORDEN, CALCULAR TOTALES Y DEVOLVER PDF
@app.post("/ordenes/")
def crear_orden(orden: OrdenCreate, db: Session = Depends(get_db)):
    total_area = 0.0
    placas_calculadas = []

    # Calcular áreas de cada placa y acumular el área total
    for p in orden.placas:
        area_subtotal = round(p.cantidad * p.ancho * p.largo, 2)
        total_area = round(total_area + area_subtotal, 2)
        placas_calculadas.append({
            "cantidad": p.cantidad,
            "ancho": p.ancho,
            "largo": p.largo,
            "area_subtotal": area_subtotal
        })

    # Calcular importes económicos
    subtotal = round(total_area * orden.precio_unitario, 2)
    iva = round(subtotal * 0.16, 2)
    total = round(subtotal + iva, 2)

    try:
        # Insertar cabecera de la orden y recuperar el folio generado
        query_orden = text("""
            INSERT INTO orden_grabados (
                cartonera, nombre_diseno, clave_diseno,
                dibujo, fecha_dibujo, fotolito, fecha_fotolito,
                prioridad, cyrel, precio_unitario,
                total_area, subtotal, iva, total
            )
            VALUES (
                :cartonera, :nombre_diseno, :clave_diseno,
                :dibujo, :fecha_dibujo, :fotolito, :fecha_fotolito,
                :prioridad, :cyrel, :precio_unitario,
                :total_area, :subtotal, :iva, :total
            )
            RETURNING id_orden
        """)

        resultado = db.execute(query_orden, {
            "cartonera": orden.cartonera,
            "nombre_diseno": orden.nombre_diseno,
            "clave_diseno": orden.clave_diseno,
            "dibujo": orden.dibujo,
            "fecha_dibujo": orden.fecha_dibujo,
            "fotolito": getattr(orden, "fotolito", None),
            "fecha_fotolito": getattr(orden, "fecha_fotolito", None),
            "prioridad": orden.prioridad,
            "cyrel": orden.cyrel,
            "precio_unitario": orden.precio_unitario,
            "total_area": total_area,
            "subtotal": subtotal,
            "iva": iva,
            "total": total
        })
        id_orden = resultado.scalar()

        # Insertar el desglose de placas vinculadas al folio
        query_placa = text("""
            INSERT INTO orden_placas (no_orden, cantidad, ancho, largo, area_subtotal)
            VALUES (:no_orden, :cantidad, :ancho, :largo, :area_subtotal)
        """)

        for placa in placas_calculadas:
            db.execute(query_placa, {
                "no_orden": id_orden,
                "cantidad": placa["cantidad"],
                "ancho": placa["ancho"],
                "largo": placa["largo"],
                "area_subtotal": placa["area_subtotal"]
            })

        # Actualizar la ruta del PDF en la base de datos
        ruta_pdf = f"pdf_generados/orden_{id_orden}.pdf"
        db.execute(
            text("UPDATE orden_grabados SET ruta_pdf = :ruta WHERE id_orden = :id"),
            {"ruta": ruta_pdf, "id": id_orden}
        )

        db.commit()

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error al guardar la orden: {str(e)}")

    # Preparar datos y generar el archivo PDF físico
    datos_pdf = orden.model_dump()
    datos_pdf.update({
        "id_orden": id_orden,
        "total_area": total_area,
        "subtotal": subtotal,
        "iva": iva,
        "total": total
    })

    generar_pdf_orden(datos_pdf, placas_calculadas, ruta_pdf)

    return FileResponse(
        path=ruta_pdf,
        media_type="application/pdf",
        filename=f"Orden_{id_orden}.pdf"
    )


# 2. AVANCE EN PLANTA (DIBUJO, FOTOLITO, CORTE)
@app.patch("/ordenes/{id_orden}/proceso")
def actualizar_proceso(id_orden: int, datos: ProcesoUpdate, db: Session = Depends(get_db)):
    etapa = datos.etapa.lower()
    if etapa not in ("dibujo", "fotolito", "corte"):
        raise HTTPException(status_code=400, detail="Etapa no válida")

    query = text(f"""
        UPDATE orden_grabados
        SET {etapa} = :operador,
            fecha_{etapa} = :fecha
        WHERE id_orden = :id_orden
    """)

    result = db.execute(query, {
        "operador": datos.operador,
        "fecha": datos.fecha,
        "id_orden": id_orden
    })
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Orden no encontrada")

    return {"mensaje": f"Etapa '{etapa}' actualizada en la orden {id_orden}"}


# 3. ADMINISTRACIÓN / FACTURACIÓN ALEGRA
@app.patch("/ordenes/{id_orden}/facturar")
def registrar_factura(id_orden: int, factura: FacturaUpdate, db: Session = Depends(get_db)):
    query = text("""
        UPDATE orden_grabados
        SET no_factura = :no_factura,
            emisor = :emisor
        WHERE id_orden = :id_orden
    """)

    result = db.execute(query, {
        "no_factura": factura.no_factura,
        "emisor": factura.emisor,
        "id_orden": id_orden
    })
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Orden no encontrada")

    return {"mensaje": f"Factura {factura.no_factura} ({factura.emisor}) registrada en la orden {id_orden}"}


# 4. HISTORIAL DIGITAL (LIBRETA)
@app.get("/ordenes/libreta/")
def consultar_libreta(cartonera: str | None = None, db: Session = Depends(get_db)):
    if cartonera:
        query = text("""
            SELECT * FROM orden_grabados
            WHERE cartonera ILIKE :cartonera
            ORDER BY id_orden DESC
        """)
        resultado = db.execute(query, {"cartonera": f"%{cartonera}%"})
    else:
        query = text("SELECT * FROM orden_grabados ORDER BY id_orden DESC")
        resultado = db.execute(query)

    return [dict(row._mapping) for row in resultado]
