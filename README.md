# Automatización de Actas

Sistema web para la automatización y gestión de actas, desarrollado con FastAPI.

## Tecnologías

- Python
- FastAPI
- Uvicorn
- Jinja2
- Bootstrap 5
- Material Design Icons

## Requisitos

Antes de instalar el proyecto, asegúrate de tener instalado:

- Python
- Git

## Instalación del proyecto

### 1. Abrir Git Bash

Abre Git Bash en la carpeta donde guardarás el proyecto.

### 2. Clonar el repositorio

```bash
git clone URL_DEL_REPOSITORIO
```

### 3. Entrar al proyecto

```bash
cd automatizacion-acta
```

### 4. Crear el entorno virtual

```bash
python -m venv venv
```

### 5. Activar el entorno virtual

En Git Bash:

```bash
source venv/Scripts/activate
```

Una vez activado, la terminal debería mostrar:

```text
(venv)
```

### 6. Instalar las dependencias

```bash
pip install -r requirements.txt
```

### 7. Configurar las variables de entorno

Crea el archivo `.env` tomando como referencia el archivo `.env.example`.

En Git Bash puedes ejecutar:

```bash
cp .env.example .env
```

Luego configura las variables necesarias dentro del archivo `.env`.

> El archivo `.env` contiene configuraciones locales y no debe subirse al repositorio.

### 8. Ejecutar el proyecto

```bash
uvicorn main:app --reload
```

El servidor estará disponible en:

```text
http://127.0.0.1:8000
```

La documentación automática de FastAPI estará disponible en:

```text
http://127.0.0.1:8000/docs
```
