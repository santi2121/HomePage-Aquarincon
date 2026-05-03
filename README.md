# AquaRincon CRUD - Acueducto Comunitario

Sistema web desarrollado con Flask para la gestion inicial de usuarios del Acueducto Vereda Rincon Santo, Guamo, Tolima. Incluye una pagina principal informativa, acceso tipo login y un asistente de inteligencia artificial local integrado con GPT4All.

## Caracteristicas

- Pagina principal institucional del acueducto.
- Formulario CRUD basico para registrar usuarios.
- Conexion a base de datos MySQL.
- Interfaz de login visual.
- Asistente IA disponible en `/ia`.
- Integracion local con GPT4All usando modelos `.gguf`.
- Estilos personalizados con HTML, CSS y JavaScript.

## Tecnologias

- Python
- Flask
- MySQL
- GPT4All
- HTML5
- CSS3
- JavaScript

## Estructura del proyecto

```text
CRUD/
|-- app.py
|-- README.md
|-- models/
|   `-- .gitkeep
|-- static/
|   |-- css/
|   |   |-- IA.css
|   |   |-- login.css
|   |   `-- style.css
|   |-- imagenes/
|   |   `-- tanque.jpeg
|   `-- js/
|       |-- login.js
|       `-- script.js
|-- templates/
|   |-- IA.html
|   |-- index.html
|   `-- login.html
`-- venv/
```

## Instalacion

1. Clonar o copiar el proyecto en el equipo.

2. Entrar a la carpeta del proyecto:

```bash
cd CRUD
```

3. Crear y activar un entorno virtual si no existe:

```bash
python -m venv venv
```

En Windows:

```bash
venv\Scripts\activate
```

4. Instalar dependencias:

```bash
pip install flask mysql-connector-python gpt4all
```

## Configuracion de la base de datos

El proyecto usa MySQL con esta configuracion por defecto en `app.py`:

```python
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "acue_db",
}
```

Crear la base de datos:

```sql
CREATE DATABASE acue_db;
USE acue_db;
```

Crear una tabla inicial para usuarios:

```sql
CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    celular VARCHAR(30) NOT NULL
);
```

## Configuracion de GPT4All local

La IA se encuentra disponible en:

```text
http://localhost:5000/ia
```

Por defecto, el sistema busca este modelo:

```text
Meta-Llama-3-8B-Instruct.Q4_0.gguf
```

Puedes colocar el archivo `.gguf` dentro de:

```text
models/
```

Tambien puedes indicar otra ruta o nombre de modelo con variables de entorno:

```bash
set GPT4ALL_MODEL=nombre-del-modelo.gguf
set GPT4ALL_MODEL_PATH=C:\ruta\a\la\carpeta\del\modelo
```

Importante: el proyecto tiene `allow_download=False`, por lo tanto no descarga modelos automaticamente. El modelo debe existir localmente.

## Ejecutar el proyecto

Con el entorno virtual activado:

```bash
python app.py
```

Luego abrir en el navegador:

```text
http://localhost:5000/
```

Rutas principales:

- `/` pagina principal del acueducto.
- `/login` pantalla de acceso.
- `/ia` asistente IA local.
- `/api/ia` API usada por el chat.
- `/api/ia/limpiar` limpia el historial de la conversacion.

## Solucion de problemas

### La IA no responde o tarda demasiado

GPT4All puede tardar bastante si el modelo es muy pesado o si el equipo tiene pocos recursos. Para mejorar el tiempo de respuesta:

- Verificar que el archivo `.gguf` exista en `models/` o en la ruta definida por `GPT4ALL_MODEL_PATH`.
- Usar un modelo mas liviano si el equipo no tiene suficiente memoria RAM.
- Probar con preguntas cortas.
- Reducir `max_tokens` en `app.py` si las respuestas tardan demasiado.
- Revisar la consola donde corre Flask para ver errores de carga del modelo.

### Error de conexion a MySQL

- Confirmar que MySQL este iniciado.
- Verificar usuario, contrasena y nombre de base de datos en `app.py`.
- Confirmar que exista la tabla `usuarios`.

### No abre el proyecto

- Revisar que Flask este instalado.
- Activar el entorno virtual.
- Ejecutar el proyecto desde la carpeta `CRUD`.

## Autores

Proyecto desarrollado para el Acueducto Vereda Rincon Santo, Guamo, Tolima.

Equipo de desarrollo:

- Carlos Santiago Leal Rodriguez
- Fernanda Diaz Olivar

## Estado del proyecto

Proyecto en desarrollo. Actualmente cuenta con interfaz principal, conexion basica a MySQL e integracion inicial con IA local GPT4All.
