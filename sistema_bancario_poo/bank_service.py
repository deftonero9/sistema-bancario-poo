from datetime import datetime
import sqlite3
from database import DatabaseManager
from models import Cuenta, Movimiento, parsear_importe_mxn, validar_nombre_completo


class ServicioBancario:
    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def abrir_cuenta(self, titular_raw: str) -> Cuenta:
        titular = validar_nombre_completo(titular_raw)
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")

        with self.db.conectar() as conn:
            cursor = conn.execute("SELECT numero_cuenta FROM cuentas;")
            existentes = {row["numero_cuenta"] for row in cursor.fetchall()}

            siguiente_num = 1
            while f"{siguiente_num:04d}" in existentes:
                siguiente_num += 1
            numero_cuenta = f"{siguiente_num:04d}"

            conn.execute(
                """
                INSERT INTO cuentas (numero_cuenta, titular, saldo_centavos, fecha_creacion)
                VALUES (?, ?, 0, ?);
                """,
                (numero_cuenta, titular, fecha_actual),
            )

        return Cuenta(
            numero_cuenta=numero_cuenta,
            titular=titular,
            saldo_centavos=0,
            fecha_creacion=fecha_actual,
        )

    def buscar_cuenta(self, numero_cuenta: str) -> Cuenta:
        codigo = numero_cuenta.strip()
        if not codigo:
            raise ValueError("Ingresa un número de cuenta para buscar.")

        with self.db.conectar() as conn:
            row = conn.execute(
                """
                SELECT numero_cuenta, titular, saldo_centavos, fecha_creacion
                FROM cuentas
                WHERE numero_cuenta = ?;
                """,
                (codigo,),
            ).fetchone()

        if row is None:
            raise LookupError(f"No existe una cuenta con el número '{codigo}'.")

        return Cuenta(
            numero_cuenta=row["numero_cuenta"],
            titular=row["titular"],
            saldo_centavos=row["saldo_centavos"],
            fecha_creacion=row["fecha_creacion"],
        )

    def obtener_historial(self, numero_cuenta: str) -> list[Movimiento]:
        self.buscar_cuenta(numero_cuenta)
        with self.db.conectar() as conn:
            rows = conn.execute(
                """
                SELECT id, numero_cuenta, tipo_operacion, importe_centavos, saldo_resultante_centavos, fecha_hora
                FROM movimientos
                WHERE numero_cuenta = ?
                ORDER BY id ASC;
                """,
                (numero_cuenta.strip(),),
            ).fetchall()

        return [
            Movimiento(
                id=r["id"],
                numero_cuenta=r["numero_cuenta"],
                tipo_operacion=r["tipo_operacion"],
                importe_centavos=r["importe_centavos"],
                saldo_resultante_centavos=r["saldo_resultante_centavos"],
                fecha_hora=r["fecha_hora"],
            )
            for r in rows
        ]

    def depositar(self, numero_cuenta: str, importe_texto: str) -> Cuenta:
        importe_centavos = parsear_importe_mxn(importe_texto)
        cuenta_actual = self.buscar_cuenta(numero_cuenta)
        nuevo_saldo = cuenta_actual.saldo_centavos + importe_centavos
        fecha_hora = datetime.now().strftime("%d/%m/%Y %H:%M")

        try:
            with self.db.conectar() as conn:
                conn.execute("BEGIN;")
                conn.execute(
                    "UPDATE cuentas SET saldo_centavos = ? WHERE numero_cuenta = ?;",
                    (nuevo_saldo, cuenta_actual.numero_cuenta),
                )
                conn.execute(
                    """
                    INSERT INTO movimientos (
                        numero_cuenta, tipo_operacion, importe_centavos, saldo_resultante_centavos, fecha_hora
                    ) VALUES (?, 'Depósito', ?, ?, ?);
                    """,
                    (cuenta_actual.numero_cuenta, importe_centavos, nuevo_saldo, fecha_hora),
                )
                conn.execute("COMMIT;")
        except sqlite3.Error as exc:
            raise RuntimeError("Error al registrar el depósito en la base de datos.") from exc

        return self.buscar_cuenta(cuenta_actual.numero_cuenta)

    def retirar(self, numero_cuenta: str, importe_texto: str) -> Cuenta:
        importe_centavos = parsear_importe_mxn(importe_texto)
        cuenta_actual = self.buscar_cuenta(numero_cuenta)

        if importe_centavos > cuenta_actual.saldo_centavos:
            raise ValueError("Saldo insuficiente para realizar el retiro.")

        nuevo_saldo = cuenta_actual.saldo_centavos - importe_centavos
        fecha_hora = datetime.now().strftime("%d/%m/%Y %H:%M")

        try:
            with self.db.conectar() as conn:
                conn.execute("BEGIN;")
                conn.execute(
                    "UPDATE cuentas SET saldo_centavos = ? WHERE numero_cuenta = ?;",
                    (nuevo_saldo, cuenta_actual.numero_cuenta),
                )
                conn.execute(
                    """
                    INSERT INTO movimientos (
                        numero_cuenta, tipo_operacion, importe_centavos, saldo_resultante_centavos, fecha_hora
                    ) VALUES (?, 'Retiro', ?, ?, ?);
                    """,
                    (cuenta_actual.numero_cuenta, importe_centavos, nuevo_saldo, fecha_hora),
                )
                conn.execute("COMMIT;")
        except sqlite3.Error as exc:
            raise RuntimeError("Error al registrar el retiro en la base de datos.") from exc

        return self.buscar_cuenta(cuenta_actual.numero_cuenta)