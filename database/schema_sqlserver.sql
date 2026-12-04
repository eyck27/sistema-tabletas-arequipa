CREATE DATABASE DB_TABLETAS_AREQUIPA;
GO

USE DB_TABLETAS_AREQUIPA;
GO

-- 1. Tabla de Usuarios del Sistema
CREATE TABLE dbo.usuarios (
    id_usuario VARCHAR(20) PRIMARY KEY,
    nombre_completo VARCHAR(120) NOT NULL,
    correo VARCHAR(100) NOT NULL UNIQUE,
    clave VARCHAR(64) NOT NULL,
    rol VARCHAR(20) NOT NULL CHECK (rol IN ('ADMINISTRADOR', 'ENCARGADO')),
    activo BIT NOT NULL DEFAULT 1
);
GO

-- 2. Tabla de Estudiantes
CREATE TABLE dbo.estudiantes (
    id_estudiante VARCHAR(20) PRIMARY KEY,
    dni CHAR(8) NOT NULL UNIQUE,
    nombres VARCHAR(80) NOT NULL,
    apellidos VARCHAR(80) NOT NULL,
    grado VARCHAR(20) NOT NULL,
    seccion VARCHAR(10) NOT NULL,
    activo BIT NOT NULL DEFAULT 1
);
GO

-- 3. Tabla de Tabletas Educativas Alldocube
CREATE TABLE dbo.tabletas (
    id_tableta VARCHAR(20) PRIMARY KEY,
    numero_serie VARCHAR(50) NOT NULL UNIQUE,
    marca VARCHAR(50) NOT NULL DEFAULT 'Alldocube',
    modelo VARCHAR(50) NOT NULL,
    estado VARCHAR(25) NOT NULL DEFAULT 'DISPONIBLE'
        CHECK (estado IN ('DISPONIBLE', 'PRESTADA', 'CON_INCIDENCIA', 'EN_MANTENIMIENTO'))
);
GO

-- 4. Tabla de Préstamos y Devoluciones
CREATE TABLE dbo.prestamos (
    id_prestamo VARCHAR(20) PRIMARY KEY,
    estudiante_id VARCHAR(20) NOT NULL,
    tableta_id VARCHAR(20) NOT NULL,
    usuario_id VARCHAR(20) NOT NULL,
    fecha_prestamo DATETIME NOT NULL DEFAULT GETDATE(),
    fecha_dev_estimada DATE NOT NULL,
    fecha_dev_real DATETIME NULL,
    observaciones VARCHAR(255) NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'ACTIVO'
        CHECK (estado IN ('ACTIVO', 'DEVUELTO')),
    CONSTRAINT FK_prestamos_estudiante FOREIGN KEY (estudiante_id) REFERENCES dbo.estudiantes(id_estudiante),
    CONSTRAINT FK_prestamos_tableta FOREIGN KEY (tableta_id) REFERENCES dbo.tabletas(id_tableta),
    CONSTRAINT FK_prestamos_usuario FOREIGN KEY (usuario_id) REFERENCES dbo.usuarios(id_usuario)
);
GO

-- 5. Tabla de Incidencias
CREATE TABLE dbo.incidencias (
    id_incidencia VARCHAR(20) PRIMARY KEY,
    tableta_id VARCHAR(20) NOT NULL,
    usuario_id VARCHAR(20) NOT NULL,
    fecha_reporte DATETIME NOT NULL DEFAULT GETDATE(),
    tipo_incidencia VARCHAR(50) NOT NULL,
    descripcion VARCHAR(255) NOT NULL,
    CONSTRAINT FK_incidencias_tableta FOREIGN KEY (tableta_id) REFERENCES dbo.tabletas(id_tableta),
    CONSTRAINT FK_incidencias_usuario FOREIGN KEY (usuario_id) REFERENCES dbo.usuarios(id_usuario)
);
GO

-- 6. Tabla de Mantenimientos y Taller
CREATE TABLE dbo.mantenimientos (
    id_mantenimiento VARCHAR(20) PRIMARY KEY,
    tableta_id VARCHAR(20) NOT NULL,
    usuario_id VARCHAR(20) NOT NULL,
    fecha_inicio DATETIME NOT NULL DEFAULT GETDATE(),
    fecha_fin DATETIME NULL,
    descripcion VARCHAR(255) NOT NULL,
    costo DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    CONSTRAINT FK_mantenimientos_tableta FOREIGN KEY (tableta_id) REFERENCES dbo.tabletas(id_tableta),
    CONSTRAINT FK_mantenimientos_usuario FOREIGN KEY (usuario_id) REFERENCES dbo.usuarios(id_usuario)
);
GO