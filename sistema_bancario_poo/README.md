# Sistema Bancario de Escritorio (POO en Python)

Aplicación de escritorio desarrollada en **Python** con interfaz gráfica en **Tkinter** y persistencia de datos en **SQLite**, creada como examen práctico final para la asignatura de **Programación Orientada a Objetos**.

* **Institución:** Universidad Tecnológica de Matamoros (UT BIS)
* **Docente:** M.E.R. Maira Selene Ríos Gómez
* **Estudiante:** Daniel Ibarra Chávez
* **Grupo:** 3IRD1MBIS
* **Fecha:** 04 de diciembre de 2026

---

## Arquitectura del Sistema (POO)

El proyecto aplica el principio de separación de responsabilidades dividiendo el código en cuatro módulos independientes:

1. **`database.py` (`DatabaseManager`)**: Gestiona la conexión con SQLite, habilita las llaves foráneas (`PRAGMA foreign_keys = ON`), crea las tablas `cuentas` y `movimientos` automáticamente al iniciar y asegura transacciones atómicas (`BEGIN` / `COMMIT`).
2. **`models.py` (`Cuenta`, `Movimiento`)**: Define las estructuras de datos y encapsula las reglas de validación de dominio (nombre completo del titular, importes positivos, máximo dos decimales y formato monetario en MXN manejando montos en centavos enteros para evitar errores de precisión).
3. **`bank_service.py` (`ServicioBancario`)**: Implementa la lógica de negocio y coordina las operaciones bancarias (`abrir_cuenta`, `buscar_cuenta`, `depositar`, `retirar`, `obtener_historial`) mediante consultas SQL parametrizadas.
4. **`app.py` (`SistemaBancarioApp`)**: Construye la interfaz gráfica en `tkinter` / `ttk`, captura los eventos del usuario, muestra alertas claras de validación y refresca el saldo y la tabla de movimientos en tiempo real.

---

## Guía de Instalación y Ejecución desde Cero

### Requisitos previos
* **Sistema operativo:** Windows, macOS o Linux.
* **Python:** Versión 3.10 o superior instalado en el equipo.
* **Dependencias externas:** Ninguna. Tanto `tkinter` como `sqlite3` forman parte de la biblioteca estándar de Python.

### Pasos para ejecutar el proyecto

1. **Clonar o descargar el repositorio:**
   ```bash
   git clone <URL_DE_TU_REPOSITORIO>
   cd sistema_bancario_poo
   ```

2. **Verificar que los 4 archivos fuente estén en el directorio:**
   * `app.py`
   * `bank_service.py`
   * `database.py`
   * `models.py`

3. **Ejecutar la aplicación desde la terminal (CMD / PowerShell / Bash):**
   ```bash
   python app.py
   ```
   *(En algunos entornos Windows puede usarse `py app.py`).*

4. **Inicialización automática de la base de datos:**
   Al ejecutarse por primera vez, el sistema creará automáticamente el archivo `banco.db` en la raíz del proyecto con las tablas relacionales `cuentas` y `movimientos` listas para operar.

---

## Manual de Usuario

### 1. Abrir una cuenta nueva
* Ubica la sección **Abrir cuenta** en la parte superior izquierda.
* Escribe el **Nombre del titular** (debe incluir al menos nombre y apellido, por ejemplo: `Caleb Zackery Toliver`).
* Haz clic en **Crear cuenta**.
* El sistema asignará un número de cuenta único de 4 dígitos (ej. `0001`), inicializará el saldo en **$0.00** y cargará la cuenta automáticamente.

### 2. Consultar una cuenta existente
* Ubica la sección **Consultar cuenta** en la parte superior derecha.
* Ingresa el **Número de cuenta** (ej. `0001`) y haz clic en **Buscar**.
* En pantalla se mostrará el nombre del titular, su saldo disponible actual y su historial completo de movimientos.

### 3. Realizar depósitos y retiros
* Con una cuenta activa seleccionada, dirígete al panel central.
* Escribe el monto en el campo **Importe (MXN)** (solo se permiten cantidades positivas con hasta dos decimales, ej. `1000` o `350.50`).
* Haz clic en **Depositar** para sumar fondos o en **Retirar** para descontar fondos (siempre que exista saldo suficiente).
* En la parte inferior de la ventana podrás confirmar el estado de la última operación realizada.

### 4. Consultar historial de movimientos
* En la tabla **Historial de movimientos** se registran cronológicamente todas las operaciones válidas con su fecha y hora, tipo (`Depósito` o `Retiro`), importe y saldo resultante tras cada movimiento.

---

## Evidencia de Pruebas Mínimas

A continuación se documentan los casos de prueba ejecutados para verificar las reglas de negocio, validaciones y persistencia en SQLite:

| Prueba | Acción realizada | Resultado esperado | Resultado obtenido | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **1. Apertura de cuenta** | Se crea la cuenta `0001` para `Caleb Zackery Toliver`. | Cuenta registrada con número único, titular visible, saldo inicial `$0.00` e historial vacío. | Se asignó la cuenta `0001`, se mostró el titular `Caleb Zackery Toliver`, saldo inicial `$0.00` y tabla vacía. | Aprobada |
| **2. Depósito y retiro válidos** | Se depositan `$1,000.00` y luego se retiran `$350.00`. | Saldo actualizado a `$650.00` y dos movimientos registrados (`Depósito` y `Retiro`). | El saldo quedó en `$650.00` con ambos movimientos registrados y estado *"Última operación: retiro registrado correctamente."* | Aprobada |
| **3. Retiro por saldo insuficiente** | Con saldo de `$650.00`, se intenta retirar `$700.00`. | Rechazo claro de la operación; saldo (`$650.00`) e historial sin cambios. | Mostró alerta *"Saldo insuficiente para realizar el retiro."*, rechazó la operación y conservó saldo e historial. | Aprobada |
| **4. Depósito con importe inválido** | Se intenta depositar `10.555` (más de dos decimales). | Rechazo claro por formato/decimales inválidos; saldo e historial intactos. | Mostró alerta *"El importe acepta como máximo dos decimales."*, rechazó la operación y dejó saldo e historial intactos. | Aprobada |
| **5. Persistencia al reiniciar** | Se cierra la app, se vuelve a abrir y se consulta la cuenta `0001`. | Se conservan titular, saldo de `$650.00` y los movimientos previos desde SQLite. | Al buscar `0001` tras reiniciar, cargó `Caleb Zackery Toliver`, saldo `$650.00` y los dos movimientos anteriores. | Aprobada |
| **6. Retiro total a cero** | Con saldo de `$650.00`, se retiran `$650.00`. | Retiro aprobado, saldo final en `$0.00` y movimiento registrado en historial. | Retiro aceptado, saldo disponible actualizado a `$0.00` y tercer movimiento agregado en el historial. | Aprobada |

*(Nota: Adjuntar las capturas de pantalla correspondientes en la carpeta `evidencias/` del repositorio).*
