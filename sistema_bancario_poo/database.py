import sqlite3
from pathlib import Path


class DatabaseManager:
    def __init__(self, db_path: str = "banco.db") -> None:
        self.db_path = Path(db_path)
        self.inicializar_bd()

    def conectar(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def inicializar_bd(self) -> None:
        with self.conectar() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS cuentas (
                    numero_cuenta TEXT PRIMARY KEY,
                    titular TEXT NOT NULL,
                    saldo_centavos INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0),
                    fecha_creacion TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS movimientos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero_cuenta TEXT NOT NULL,
                    tipo_operacion TEXT NOT NULL CHECK (tipo_operacion IN ('Depósito', 'Retiro')),
                    importe_centavos INTEGER NOT NULL CHECK (importe_centavos > 0),
                    saldo_resultante_centavos INTEGER NOT NULL CHECK (saldo_resultante_centavos >= 0),
                    fecha_hora TEXT NOT NULL,
                    FOREIGN KEY (numero_cuenta) REFERENCES cuentas (numero_cuenta)
                );
                """
            )