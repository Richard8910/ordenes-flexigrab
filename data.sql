CREATE TYPE emisor_factura AS ENUM ('Emma', 'Libra');
CREATE TYPE tipo_prioridad AS ENUM ('Normal', 'Urgente');
CREATE TYPE calibre_cyrel AS ENUM ('250', '185', '155', '112', 'Negativo');
CREATE TYPE operador AS ENUM ('Hector','Ricardo');

CREATE TABLE orden_grabados(
    id_orden SERIAL PRIMARY KEY,
    cartonera VARCHAR(100) NOT NULL,
    nombre_diseno VARCHAR(100) NOT NULL,
    clave_diseno VARCHAR(50) NOT NULL,
    prioridad tipo_prioridad NOT NULL,
    cyrel calibre_cyrel NOT NULL,
    dibujo operador NOT NULL,
    fecha_dibujo DATE DEFAULT NULL,
    hora_dibujo TIME DEFAULT NULL,
    fotolito operador DEFAULT NULL,
    fecha_fotolito DATE DEFAULT NULL,
    hora_fotolito TIME DEFAULT NULL,
    corte operador DEFAULT NULL,
    fecha_corte DATE DEFAULT NULL,
    hora_corte TIME DEFAULT NULL,
    remisiono VARCHAR(100) DEFAULT NULL,
    no_remision VARCHAR(50) DEFAULT NULL,
    no_factura VARCHAR(30) DEFAULT NULL,
    emisor emisor_factura DEFAULT NULL,
    total_area DECIMAL(10,2) NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL DEFAULT 0.65 CHECK (precio_unitario IN(0.60, 0.65)),
    subtotal DECIMAL(10,2) NOT NULL,
    iva DECIMAL(10,2) NOT NULL,
    total DECIMAL(10,2) NOT NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ruta_pdf VARCHAR(255) DEFAULT NULL
);

ALTER SEQUENCE orden_grabados_id_orden_seq RESTART WITH 6132;

CREATE TABLE orden_placas(
    id_placa SERIAL PRIMARY KEY,
    no_orden INT NOT NULL REFERENCES orden_grabados(id_orden) ON DELETE CASCADE,
    cantidad INT NOT NULL,
    ancho DECIMAL(8,2) NOT NULL,
    largo DECIMAL(8,2) NOT NULL,
    area_subtotal DECIMAL(10,2) NOT NULL
);