import os
from jinja2 import Template
from xhtml2pdf import pisa

HTML_ORDEN = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <style>
        @page {
            size: letter portrait;
            margin: 1.5cm;
        }
        body {
            font-family: Helvetica, Roboto, sans-serif;
            font-size: 11pt;
            color: #000000;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        .linea-dato {
            border-bottom: 1px solid #000000;
            padding-left: 6px;
            font-weight: bold;
        }
        .num-orden {
            font-size: 16pt;
            font-weight: bold;
            text-align: right;
        }
        .tabla-procesos td {
            padding: 5px 4px;
            vertical-align: bottom;
        }
        .tabla-procesos .linea-proc {
            border-bottom: 1px solid #000000;
            text-align: center;
        }
        .casilla {
            display: inline-block;
            border: 1px solid #000000;
            width: 24px;
            height: 16px;
            text-align: center;
            font-weight: bold;
            line-height: 16px;
        }
        .seccion-espacio {
            margin-top: 18px;
        }
        .titulo-placas {
            font-weight: bold;
            margin-bottom: 8px;
        }
        .tabla-medidas td {
            padding: 3px 6px;
        }
        .tabla-totales td {
            padding: 3px 6px;
            text-align: right;
        }
        .total-final {
            font-size: 13pt;
            font-weight: bold;
            border-top: 1px solid #000000;
        }
    </style>
</head>
<body>

    <!-- 1. ENCABEZADO -->
    <table>
        <tr>
            <td width="13%">Cartonera:</td>
            <td width="47%" class="linea-dato">{{ orden.cartonera or '' }}</td>
            <td width="40%" class="num-orden">No. DE ORDEN: {{ orden.id_orden }}</td>
        </tr>
    </table>

    <table style="margin-top: 10px;">
        <tr>
            <td width="28%">Nombre del Diseño o cliente:</td>
            <td width="72%" class="linea-dato">{{ orden.nombre_diseno or '' }}</td>
        </tr>
    </table>

    <table style="margin-top: 10px;">
        <tr>
            <td width="8%">Clave:</td>
            <td width="40%" class="linea-dato">{{ orden.clave_diseno or '' }}</td>
            <td width="2%"></td>
            <td width="20%">No. de Factura:</td>
            <td width="30%" class="linea-dato">
                {{ orden.no_factura or '' }} {{ '(' + orden.emisor + ')' if orden.emisor else '' }}
            </td>
        </tr>
    </table>

    <!-- 2. TABLA DE PROCESOS -->
    <table class="tabla-procesos seccion-espacio">
        <tr>
            <td width="16%"></td>
            <td width="34%" style="text-align: center; font-weight: bold;">Hecho por</td>
            <td width="25%" style="text-align: center; font-weight: bold;">Fecha</td>
            <td width="25%" style="text-align: center; font-weight: bold;">Hora Final de Proceso</td>
        </tr>
        <tr>
            <td>Dibujo</td>
            <td class="linea-proc">{{ orden.dibujo or '&nbsp;' }}</td>
            <td class="linea-proc">{{ orden.fecha_dibujo or '&nbsp;' }}</td>
            <td class="linea-proc">{{ orden.hora_dibujo or '&nbsp;' }}</td>
        </tr>
        <tr>
            <td>Fotolito</td>
            <td class="linea-proc">{{ orden.fotolito or '&nbsp;' }}</td>
            <td class="linea-proc">{{ orden.fecha_fotolito or '&nbsp;' }}</td>
            <td class="linea-proc">{{ orden.hora_fotolito or '&nbsp;' }}</td>
        </tr>
        <tr>
            <td>Corte</td>
            <td class="linea-proc">{{ orden.corte or '&nbsp;' }}</td>
            <td class="linea-proc">{{ orden.fecha_corte or '&nbsp;' }}</td>
            <td class="linea-proc">{{ orden.hora_corte or '&nbsp;' }}</td>
        </tr>
    </table>

    <!-- REMISIONÓ -->
    <table style="margin-top: 10px;">
        <tr>
            <td width="16%">Remisionó</td>
            <td width="34%" class="linea-dato">{{ orden.remisiono or '&nbsp;' }}</td>
            <td width="16%" style="padding-left: 10px;">N° de Rem</td>
            <td width="34%" class="linea-dato">{{ orden.no_remision or '&nbsp;' }}</td>
        </tr>
    </table>

    <!-- 3. CASILLAS DE PRIORIDAD Y CYREL -->
    <table class="seccion-espacio" style="font-size: 13pt;">
        <tr>
            <td width="22%">NORMAL</td>
            <td width="15%">
                <span class="casilla">{{ 'X' if orden.prioridad == 'Normal' else '&nbsp;' }}</span>
            </td>
            <td width="15%"></td>
            <td width="25%">URGENTE</td>
            <td width="23%">
                <span class="casilla">{{ 'X' if orden.prioridad == 'Urgente' else '&nbsp;' }}</span>
            </td>
        </tr>
    </table>

    <table class="seccion-espacio">
        <tr>
            <td width="14%" style="font-size: 14pt; font-weight: bold;">cyrel</td>
            <td width="17%">250 <span class="casilla">{{ 'X' if orden.cyrel == '250' else '&nbsp;' }}</span></td>
            <td width="17%">185 <span class="casilla">{{ 'X' if orden.cyrel == '185' else '&nbsp;' }}</span></td>
            <td width="17%">155 <span class="casilla">{{ 'X' if orden.cyrel == '155' else '&nbsp;' }}</span></td>
            <td width="17%">112 <span class="casilla">{{ 'X' if orden.cyrel == '112' else '&nbsp;' }}</span></td>
            <td width="18%">NEGATIVO <span class="casilla">{{ 'X' if orden.cyrel == 'Negativo' else '&nbsp;' }}</span></td>
        </tr>
    </table>

    <!-- 4. PLACAS - DIMENSIONES Y ÁREA TOTAL -->
    <div class="seccion-espacio">
        <div class="titulo-placas">Placas -Dimensiones-</div>
        <table>
            <tr>
                <!-- Columna izquierda: desglose de medidas -->
                <td width="55%" style="vertical-align: top;">
                    <table class="tabla-medidas">
                        {% for p in placas %}
                        <tr>
                            <td width="55%">{{ p.cantidad }}.- {{ p.ancho }} x {{ p.largo }}</td>
                            <td width="45%" style="text-align: right;">{{ "%.2f"|format(p.area_subtotal) }}</td>
                        </tr>
                        {% endfor %}
                    </table>
                </td>
                <!-- Columna derecha: área total como en el formato llenado -->
                <td width="45%" style="vertical-align: middle; text-align: center; font-size: 13pt; font-weight: bold;">
                    {{ "%.2f"|format(orden.total_area) }} cm<sup>2</sup>
                </td>
            </tr>
        </table>
    </div>

    <!-- 5. TOTALES ECONÓMICOS (Esquina inferior derecha) -->
    <table style="margin-top: 40px;">
        <tr>
            <td width="60%"></td>
            <td width="40%">
                <table class="tabla-totales">
                    <tr>
                        <td>Subtotal:</td>
                        <td>${{ "%.2f"|format(orden.subtotal) }}</td>
                    </tr>
                    <tr>
                        <td>IVA (16%):</td>
                        <td>${{ "%.2f"|format(orden.iva) }}</td>
                    </tr>
                    <tr>
                        <td class="total-final">Total:</td>
                        <td class="total-final">${{ "%.2f"|format(orden.total) }}</td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>

</body>
</html>
"""


def generar_pdf_orden(datos_orden: dict, placas: list[dict], ruta_salida: str):
    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    html_renderizado = Template(HTML_ORDEN).render(orden=datos_orden, placas=placas)

    with open(ruta_salida, "wb") as archivo_pdf:
        estado = pisa.CreatePDF(html_renderizado, dest=archivo_pdf)

    if estado.err:
        raise Exception("Error al generar el PDF")


if __name__ == "__main__":
    # Prueba replicando los datos exactos de tu hoja escrita a mano
    orden_prueba = {
        "id_orden": 6118,
        "cartonera": "Rodolfo Garcia",
        "diseno": "IUSA",
        "clave": "Caja 2",
        "no_factura": None,
        "emisor": None,
        "dibujo": "Ricardo",
        "fecha_dibujo": "30/12/2026",
        "hora_dibujo": "11:30",
        "fotolito": "Hector",
        "fecha_fotolito": "30/12/2026",
        "hora_fotolito": "12:15",
        "corte": "",
        "fecha_corte": "",
        "hora_corte": "",
        "remisiono": "",
        "no_rem": "",
        "prioridad": "Normal",
        "cyrel": "250",
        "total_area": 2040.00,
        "subtotal": 1326.00,
        "iva": 212.16,
        "total": 1538.16,
    }

    placas_prueba = [
        {"cantidad": 6, "ancho": 17, "largo": 11, "area_subtotal": 1122.00},
        {"cantidad": 3, "ancho": 11, "largo": 9, "area_subtotal": 297.00},
        {"cantidad": 3, "ancho": 11, "largo": 9, "area_subtotal": 297.00},
        {"cantidad": 9, "ancho": 6, "largo": 6, "area_subtotal": 324.00},
    ]

    ruta = "pdf_generados/orden_6118_prueba.pdf"
    generar_pdf_orden(orden_prueba, placas_prueba, ruta)
    print(f"PDF generado correctamente en: {ruta}")
