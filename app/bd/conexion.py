"""Conexión a SQLite y creación automática del esquema.

La base de datos ``miauwopciones.db`` se crea en la raíz del proyecto la
primera vez que se inicia la API. También se siembran datos de demostración
para que el catálogo no aparezca vacío en la primera ejecución.
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.seguridad import ahora_iso, hash_password

# Permite usar otra ubicación (útil en pruebas): MIAUWOPCIONES_DB=...
RUTA_BD = Path(
    os.getenv(
        "MIAUWOPCIONES_DB",
        str(Path(__file__).resolve().parents[2] / "miauwopciones.db"),
    )
)

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre        TEXT    NOT NULL,
    email         TEXT    NOT NULL COLLATE NOCASE UNIQUE,
    password_hash TEXT    NOT NULL,
    telefono      TEXT    NOT NULL DEFAULT '',
    ciudad        TEXT    NOT NULL DEFAULT '',
    rol           TEXT    NOT NULL DEFAULT 'adoptante'
                          CHECK (rol IN ('adoptante', 'refugio', 'admin')),
    creado_en     TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS sesiones (
    token      TEXT    PRIMARY KEY,
    usuario_id INTEGER NOT NULL,
    creado_en  TEXT    NOT NULL,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_sesiones_usuario ON sesiones (usuario_id);

CREATE TABLE IF NOT EXISTS gatos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre        TEXT    NOT NULL,
    edad_meses    INTEGER NOT NULL DEFAULT 0 CHECK (edad_meses >= 0),
    sexo          TEXT    NOT NULL CHECK (sexo IN ('macho', 'hembra')),
    raza          TEXT    NOT NULL DEFAULT 'Mestizo',
    descripcion   TEXT    NOT NULL DEFAULT '',
    foto_url      TEXT    NOT NULL DEFAULT '',
    vacunado      INTEGER NOT NULL DEFAULT 0 CHECK (vacunado IN (0, 1)),
    esterilizado  INTEGER NOT NULL DEFAULT 0 CHECK (esterilizado IN (0, 1)),
    estado        TEXT    NOT NULL DEFAULT 'disponible'
                          CHECK (estado IN ('disponible', 'en_proceso', 'adoptado')),
    refugio_id    INTEGER NOT NULL,
    creado_en     TEXT    NOT NULL,
    FOREIGN KEY (refugio_id) REFERENCES usuarios (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_gatos_estado ON gatos (estado);
CREATE INDEX IF NOT EXISTS idx_gatos_refugio ON gatos (refugio_id);

CREATE TABLE IF NOT EXISTS adopciones (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    gato_id      INTEGER NOT NULL,
    adoptante_id INTEGER NOT NULL,
    mensaje      TEXT    NOT NULL DEFAULT '',
    estado       TEXT    NOT NULL DEFAULT 'pendiente'
                         CHECK (estado IN ('pendiente', 'aprobada', 'rechazada')),
    creado_en    TEXT    NOT NULL,
    revisado_en  TEXT,
    revisado_por INTEGER,
    FOREIGN KEY (gato_id) REFERENCES gatos (id) ON DELETE CASCADE,
    FOREIGN KEY (adoptante_id) REFERENCES usuarios (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_adopciones_gato ON adopciones (gato_id);
CREATE INDEX IF NOT EXISTS idx_adopciones_adoptante ON adopciones (adoptante_id);
CREATE INDEX IF NOT EXISTS idx_adopciones_estado ON adopciones (estado);

-- Semana 3: collares IoT simulados y su historial de ubicaciones.
CREATE TABLE IF NOT EXISTS dispositivos_iot (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    gato_id        INTEGER NOT NULL UNIQUE,
    dispositivo_id TEXT    NOT NULL UNIQUE,
    estado         TEXT    NOT NULL DEFAULT 'activo'
                           CHECK (estado IN ('activo', 'inactivo', 'mantenimiento')),
    bateria        INTEGER NOT NULL DEFAULT 100 CHECK (bateria BETWEEN 0 AND 100),
    lat            REAL    NOT NULL,
    lon            REAL    NOT NULL,
    precision_m    INTEGER NOT NULL DEFAULT 10 CHECK (precision_m > 0),
    actualizado_en TEXT    NOT NULL,
    FOREIGN KEY (gato_id) REFERENCES gatos (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ubicaciones_iot (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    dispositivo_id INTEGER NOT NULL,
    lat            REAL    NOT NULL,
    lon            REAL    NOT NULL,
    precision_m    INTEGER NOT NULL DEFAULT 10,
    bateria        INTEGER,
    registrado_en  TEXT    NOT NULL,
    FOREIGN KEY (dispositivo_id) REFERENCES dispositivos_iot (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_dispositivos_iot_estado ON dispositivos_iot (estado);
CREATE INDEX IF NOT EXISTS idx_ubicaciones_iot_dispositivo
    ON ubicaciones_iot (dispositivo_id, registrado_en);
"""


def obtener_conexion() -> sqlite3.Connection:
    """Abre una conexión con filas tipo diccionario y llaves foráneas activas."""
    RUTA_BD.parent.mkdir(parents=True, exist_ok=True)
    conexion_bd = sqlite3.connect(RUTA_BD)
    conexion_bd.row_factory = sqlite3.Row
    conexion_bd.execute("PRAGMA foreign_keys = ON")
    return conexion_bd


@contextmanager
def conexion() -> Iterator[sqlite3.Connection]:
    """Context manager: hace commit si todo sale bien y rollback si hay error."""
    conexion_bd = obtener_conexion()
    try:
        yield conexion_bd
        conexion_bd.commit()
    except Exception:
        conexion_bd.rollback()
        raise
    finally:
        conexion_bd.close()


def fila_a_dict(fila: sqlite3.Row | None) -> dict | None:
    """Convierte una fila de SQLite en un diccionario serializable."""
    return dict(fila) if fila is not None else None


def filas_a_dicts(filas: list[sqlite3.Row]) -> list[dict]:
    return [dict(fila) for fila in filas]


def inicializar_bd() -> None:
    """Crea tablas, índices y datos demo si la base está recién creada."""
    with conexion() as conexion_bd:
        conexion_bd.executescript(ESQUEMA)
        _asegurar_migraciones(conexion_bd)
        _sembrar_demo(conexion_bd)
        _sembrar_demo_iot(conexion_bd)


def _asegurar_migraciones(conexion_bd: sqlite3.Connection) -> None:
    """Agrega columnas nuevas a bases creadas en la Semana 1.

    SQLite no permite ``ALTER TABLE ... IF NOT EXISTS``, por eso se consulta
    ``PRAGMA table_info`` antes de modificar la tabla. Así quien ya tenía la
    base de la entrega anterior puede actualizar sin borrar sus datos.
    """
    columnas = {
        fila["name"] for fila in conexion_bd.execute("PRAGMA table_info(adopciones)")
    }
    if "revisado_en" not in columnas:
        conexion_bd.execute("ALTER TABLE adopciones ADD COLUMN revisado_en TEXT")
    if "revisado_por" not in columnas:
        conexion_bd.execute("ALTER TABLE adopciones ADD COLUMN revisado_por INTEGER")


def _sembrar_demo(conexion_bd: sqlite3.Connection) -> None:
    """Inserta un refugio, usuarios de prueba y gatitos la primera vez."""
    total = conexion_bd.execute("SELECT COUNT(*) AS total FROM usuarios").fetchone()["total"]
    if total:
        return

    ahora = ahora_iso()
    usuarios_demo = [
        (
            "Refugio Patitas Felices",
            "refugio@miauwopciones.com",
            "miauw123",
            "+57 300 111 2233",
            "Bogotá",
            "refugio",
        ),
        (
            "Administrador Miauw",
            "admin@miauwopciones.com",
            "admin123",
            "+57 300 000 0000",
            "Bogotá",
            "admin",
        ),
        (
            "Ana Adoptante",
            "adoptante@miauwopciones.com",
            "miauw123",
            "+57 310 555 7788",
            "Medellín",
            "adoptante",
        ),
    ]

    for nombre, email, password, telefono, ciudad, rol in usuarios_demo:
        conexion_bd.execute(
            """
            INSERT INTO usuarios (nombre, email, password_hash, telefono, ciudad, rol, creado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (nombre, email, hash_password(password), telefono, ciudad, rol, ahora),
        )

    refugio_id = conexion_bd.execute(
        "SELECT id FROM usuarios WHERE email = ?", ("refugio@miauwopciones.com",)
    ).fetchone()["id"]

    gatitos_demo = [
        (
            "Michi",
            8,
            "macho",
            "Criollo",
            "Michi es un explorador curioso al que le encanta dormir en cajas y "
            "perseguir juguetes con plumas. Se lleva bien con niños y otros gatos.",
            "https://images.unsplash.com/photo-1518791841217-8f162f1e1131?auto=format&fit=crop&w=600&q=60",
            1,
            1,
        ),
        (
            "Luna",
            14,
            "hembra",
            "Siamés",
            "Luna es tranquila, cariñosa y muy conversadora. Busca un hogar donde "
            "pueda tomar el sol junto a una ventana y recibir mimos sin prisa.",
            "https://images.unsplash.com/photo-1574158622682-e40e69881006?auto=format&fit=crop&w=600&q=60",
            1,
            1,
        ),
        (
            "Tofu",
            5,
            "macho",
            "Mestizo",
            "Tofu es pura energía: salta, juega y luego se queda dormido en tu regazo. "
            "Ideal para una familia activa que quiera un compañero divertido.",
            "https://images.unsplash.com/photo-1592194996308-7b43878e84a6?auto=format&fit=crop&w=600&q=60",
            0,
            0,
        ),
        (
            "Canela",
            24,
            "hembra",
            "Naranja europeo",
            "Canela es una gatita adulta muy dulce y agradecida. Ya sabe usar el "
            "arenero y convive sin problema con perros sociables.",
            "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?auto=format&fit=crop&w=600&q=60",
            1,
            0,
        ),
        (
            "Bigotes",
            3,
            "macho",
            "Criollo",
            "Bigotes es el más pequeño de la camada. Necesita una familia paciente "
            "que lo acompañe en sus primeras semanas y le enseñe que el mundo es seguro.",
            "",
            0,
            0,
        ),
    ]

    for nombre, edad, sexo, raza, descripcion, foto, vacunado, esterilizado in gatitos_demo:
        conexion_bd.execute(
            """
            INSERT INTO gatos (
                nombre, edad_meses, sexo, raza, descripcion, foto_url,
                vacunado, esterilizado, estado, refugio_id, creado_en
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'disponible', ?, ?)
            """,
            (nombre, edad, sexo, raza, descripcion, foto, vacunado, esterilizado, refugio_id, ahora),
        )

    # Una solicitud pendiente de demostración para que el panel del refugio
    # tenga contenido desde el primer arranque.
    fila_adoptante = conexion_bd.execute(
        "SELECT id FROM usuarios WHERE email = ?", ("adoptante@miauwopciones.com",)
    ).fetchone()
    tofu = conexion_bd.execute(
        "SELECT id FROM gatos WHERE nombre = ?", ("Tofu",)
    ).fetchone()
    if fila_adoptante is None or tofu is None:
        return

    adoptante_id = fila_adoptante["id"]
    conexion_bd.execute(
        """
        INSERT INTO adopciones (gato_id, adoptante_id, mensaje, estado, creado_en)
        VALUES (?, ?, ?, 'pendiente', ?)
        """,
        (
            tofu["id"],
            adoptante_id,
            "Vivo en un apartamento amplio y tengo experiencia cuidando gatos "
            "juguetones. ¡Me encantaría darle un hogar a Tofu!",
            ahora,
        ),
    )
    conexion_bd.execute(
        "UPDATE gatos SET estado = 'en_proceso' WHERE id = ?", (tofu["id"],)
    )


def _sembrar_demo_iot(conexion_bd: sqlite3.Connection) -> None:
    """Crea gatitos adoptados con collar IoT y ubicaciones de ejemplo.

    Se ejecuta también en bases antiguas: si no hay dispositivos, agrega tres
    adopciones aprobadas con coordenadas alrededor de Bogotá para que el mapa
    del administrador tenga contenido desde el primer arranque.
    """
    total = conexion_bd.execute(
        "SELECT COUNT(*) AS total FROM dispositivos_iot"
    ).fetchone()["total"]
    if total:
        return

    ahora = ahora_iso()
    admin = conexion_bd.execute(
        "SELECT id FROM usuarios WHERE rol = 'admin' ORDER BY id LIMIT 1"
    ).fetchone()
    refugio = conexion_bd.execute(
        "SELECT id FROM usuarios WHERE rol = 'refugio' ORDER BY id LIMIT 1"
    ).fetchone()
    adoptante = conexion_bd.execute(
        "SELECT id FROM usuarios WHERE rol = 'adoptante' ORDER BY id LIMIT 1"
    ).fetchone()
    if admin is None or refugio is None or adoptante is None:
        return

    demos = [
        ("Miso", "Collar-MISO-001", 4.7110, -74.0721, 87, "Centro de Bogotá"),
        ("Pelusa", "Collar-PELUSA-002", 4.7350, -74.0550, 64, "Zona norte"),
        ("Chocolate", "Collar-CHOCO-003", 4.6900, -74.0400, 92, "Zona sur"),
    ]

    for nombre, dispositivo_id, lat, lon, bateria, sector in demos:
        cursor = conexion_bd.execute(
            """
            INSERT INTO gatos (
                nombre, edad_meses, sexo, raza, descripcion, foto_url,
                vacunado, esterilizado, estado, refugio_id, creado_en
            )
            VALUES (?, ?, ?, ?, ?, ?, 1, 1, 'adoptado', ?, ?)
            """,
            (
                nombre,
                12,
                "hembra" if nombre != "Chocolate" else "macho",
                "Mestizo",
                f"{nombre} fue adoptado/a y reporta su ubicación desde un collar IoT simulado ({sector}).",
                "https://images.unsplash.com/photo-1518791841217-8f162f1e1131?auto=format&fit=crop&w=600&q=60",
                refugio["id"],
                ahora,
            ),
        )
        gato_id = cursor.lastrowid
        conexion_bd.execute(
            """
            INSERT INTO adopciones (
                gato_id, adoptante_id, mensaje, estado, creado_en, revisado_en, revisado_por
            )
            VALUES (?, ?, ?, 'aprobada', ?, ?, ?)
            """,
            (
                gato_id,
                adoptante["id"],
                "Adopción de demostración para el panel IoT.",
                ahora,
                ahora,
                admin["id"],
            ),
        )
        dispositivo = conexion_bd.execute(
            """
            INSERT INTO dispositivos_iot (
                gato_id, dispositivo_id, estado, bateria, lat, lon, precision_m, actualizado_en
            )
            VALUES (?, ?, 'activo', ?, ?, ?, 12, ?)
            """,
            (gato_id, dispositivo_id, bateria, lat, lon, ahora),
        )
        conexion_bd.execute(
            """
            INSERT INTO ubicaciones_iot (
                dispositivo_id, lat, lon, precision_m, bateria, registrado_en
            )
            VALUES (?, ?, ?, 12, ?, ?)
            """,
            (dispositivo.lastrowid, lat, lon, bateria, ahora),
        )
