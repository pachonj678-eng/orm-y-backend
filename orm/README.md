# CRUD de inventario: Flask + SQLAlchemy y Svelte

Aplicación para administrar categorías, productos y entradas de inventario. El frontend consume la API REST del backend y permite listar, crear, editar y eliminar cada tipo de registro.

## Requisitos

- Python 3.10 o posterior
- Node.js 20 o posterior y npm
- MySQL o MariaDB

## Base de datos y backend

1. Crea la base de datos:

   ```sql
   CREATE DATABASE db_products CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

2. Desde `orm/backend`, crea y activa un entorno virtual, instala dependencias e inicia la API:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   py main.py
   ```

   La configuración predeterminada conecta con `root` sin contraseña en `localhost` y la base `db_products`. Para usar otros datos de conexión, define `DATABASE_URL`, por ejemplo:

   ```powershell
   $env:DATABASE_URL = "mysql+pymysql://usuario:clave@localhost/db_products"
   ```

   El backend crea las tablas al arrancar. La API queda disponible en `http://127.0.0.1:5000` y la documentación Swagger en `http://127.0.0.1:5000/apidocs/`.

## Frontend Svelte

En otra terminal, desde `orm/frontend`:

```powershell
npm install
Copy-Item .env.example .env
npm run dev
```

Abre la URL que muestra Vite (normalmente `http://localhost:5173`). Si la API está en otra dirección, cambia `VITE_API_URL` en el archivo `.env` y reinicia Vite.

Para generar la versión de producción, ejecuta `npm run build`; los archivos se generan en `orm/frontend/dist`.

## Publicar en GitHub Pages

El workflow `.github/workflows/deploy-pages.yml` compila y publica el frontend al hacer push a `main`. El sitio queda en `https://pachonj678-eng.github.io/orm-y-backend/`.

GitHub Pages aloja archivos estáticos, no ejecuta Flask ni MySQL. Para habilitar el CRUD en el sitio publicado, despliega también el backend en un servicio accesible por HTTPS y agrega en GitHub, en **Settings → Secrets and variables → Actions → Variables**, una variable `VITE_API_URL` con la URL base pública de la API. El workflow la incorporará durante la compilación. Si no está configurada, el sitio informa que falta el backend; no se publican la base SQLite local ni sus datos de muestra.

## Desplegar la API y MySQL en Railway

1. En Railway, crea un proyecto y agrega un servicio **MySQL**.
2. Agrega un servicio desde el repositorio `pachonj678-eng/orm-y-backend`. En sus ajustes establece **Root Directory** como `/orm/backend`; Railway detectará el `Dockerfile` de esa carpeta.
3. En las variables del servicio de la API, crea `DATABASE_URL` con la referencia al servicio MySQL: `${{ MySQL.MYSQL_URL }}`. Si el servicio de base de datos tiene otro nombre, úsalo en la referencia.
4. Despliega y, en los ajustes de Networking del servicio de la API, genera un dominio público. La API debe responder en `https://<dominio>/`.
5. En GitHub, abre **Settings → Secrets and variables → Actions → Variables** y agrega `VITE_API_URL` con ese dominio HTTPS, sin una barra final.
6. Ejecuta de nuevo **Deploy frontend to GitHub Pages** para compilar el frontend con la URL del backend.

El backend crea las tablas al iniciar. La nueva base de datos de Railway empieza vacía; los registros que se crearon en la SQLite local no se copian automáticamente.

## Pruebas del backend

Desde `orm/backend`, ejecuta:

```powershell
py -m unittest discover -s tests -v
```

Las pruebas usan SQLite en memoria y no requieren una instancia MySQL.

## API disponible

Todos los recursos tienen operaciones de listado, detalle, creación, actualización parcial (`PUT`) y eliminación:

| Recurso | Colección | Detalle |
| --- | --- | --- |
| Categorías | `/categorias` | `/categorias/{id}` |
| Productos | `/products` | `/products/{id}` |
| Entradas | `/entradas` | `/entradas/{id}` |

Las entradas se crean con `entra_producto_id`, `entra_cantidad`, `entra_factura`, `entra_stand` y `entra_ubicacion`; sus respuestas usan `producto_id`, `cantidad`, `factura`, `stand` y `ubicacion`. El producto requiere nombre, precio mayor que cero, stock mínimo entero no negativo y una categoría existente. Las entradas requieren producto existente y cantidad entera positiva. Los errores se devuelven en JSON; los conflictos al eliminar registros relacionados responden con HTTP 409.

Las rutas para probar cada operación están documentadas en Swagger y se pueden ejecutar también desde Postman.
