# Sistema de Gestión y Control de Tabletas Educativas — I.E. Señor de Arequipa

Aplicación de escritorio desarrollada en **Python (POO)** bajo una arquitectura modular en capas (**N-Tier**) con interfaz gráfica moderna en **CustomTkinter** y persistencia relacional en **Microsoft SQL Server**.

## Características Principales
* **Control de Acceso por Roles (RF16, RF17):** Autenticación segura con contraseñas cifradas (SHA-256) y permisos diferenciados para `ADMINISTRADOR`, `DOCENTE` y `PERSONAL_ADMINISTRATIVO`.
* **Gestión de Estudiantes y Parque Alldocube (RF01–RF05):** Registro, validación de DNI único y control de estados operativos (`DISPONIBLE`, `PRESTADA`, `EN_MANTENIMIENTO`, `CON_INCIDENCIA`).
* **Préstamos y Devoluciones ACID (RF06–RF09, RNF06):** Garantiza la regla de asignación única (una tableta por estudiante y una tableta disponible por préstamo) mediante transacciones atómicas en SQL Server.
* **Incidencias y Mantenimiento Técnico (RF10–RF12):** Trazabilidad completa de fallas e ingresos a taller técnico.
* **Reportes Institucionales (RF15):** Exportación directa a formato CSV compatible con Microsoft Excel.

## Estructura del Proyecto
```text
sistema_tabletas_arequipa/
├── database/schema_sqlserver.sql   # Script DDL T-SQL con tablas, restricciones e índices
├── backend/
│   ├── config.py                   # Conexión centralizada pyodbc + dotenv
│   ├── models.py                   # Clases POO y Enumeraciones (Diagrama UML)
│   └── services.py                 # Lógica de negocio y transacciones SQL
├── frontend/
│   ├── app.py                      # Login y navegación principal por roles
│   └── views.py                    # Vistas modulares (Estudiantes, Tabletas, Préstamos, Taller, Usuarios, Reportes)
├── main.py                         # Punto de entrada de la aplicación
└── requirements.txt                # Dependencias Python