# Búsqueda semántica con PostgreSQL y pgvector

Compará búsqueda semántica y búsqueda por palabras sobre cinco fichas de soporte en español. El modelo corre localmente en CPU y PostgreSQL guarda tanto los vectores como la representación léxica.

## Requisitos

- Linux, macOS o Windows con WSL 2 y Docker integrado con la distribución. Usá Bash para todos los pasos.
- Git, Docker en ejecución y Docker Compose v2 con soporte para `up --wait`. Necesitás permiso para usar Docker, no una cuenta de PostgreSQL existente.
- Python 3.11 o 3.12 con `venv`, y conexión a internet para la instalación y la descarga inicial del modelo. No necesitás GPU ni credenciales de un proveedor de IA.

## Instalación

1. Cloná el repositorio y entrá a su carpeta:

```bash
git clone https://github.com/frenchita/pgvector-semantic-search.git
cd pgvector-semantic-search
```

2. Copiá la configuración y levantá PostgreSQL:

```bash
cp .env.example .env
docker compose up -d --wait
```

3. Creá el entorno de Python e instalá las dependencias:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Configuración

- `POSTGRES_PASSWORD`: elegís vos el valor. `change-me-local-only` es un placeholder funcional para una demo local descartable, no una contraseña para producción. Si querés cambiarlo, hacelo antes del primer arranque. PostgreSQL usa esta variable al inicializar el volumen, no para cambiar contraseñas en una base existente.
- `PG_PORT`: elegí un puerto local libre. El valor de ejemplo, `5433`, apunta al puerto `5432` del contenedor y solo se publica en `127.0.0.1`.

Dejá `.env` en la raíz. Compose y Python leen esas variables de entorno; si ya las exportaste en la terminal, prevalecen sobre el archivo. El usuario y la base de la demo se llaman `search_app` y `search_demo` respectivamente.

## Ejecución

Con el entorno virtual activo, cargá los datos. La primera corrida descarga el modelo multilingüe en la caché local. Volver a cargar actualiza por ID, pero no borra filas que ya no estén en el JSON.

```bash
python app.py seed
```

Salida esperada con los datos originales:

```text
Loaded 5 documents.
```

Compará las dos consultas:

```bash
python app.py search "quiero recuperar mi dinero"
python app.py search "reembolso"
```

La primera imprime las siguientes cabeceras, con tres títulos entre ambas. Fijate dónde queda `Reembolso de una compra`: el número de resultados no mide la relevancia.

```text
SEMANTIC (top 3): 3
KEYWORDS (top 3): 0
```

La segunda imprime este bloque léxico después de sus resultados semánticos:

```text
KEYWORDS (top 3): 1
1. Reembolso de una compra
```

## Estructura del proyecto

```text
.
├── .env.example       Configuración de ejemplo para PostgreSQL y el cliente.
├── .gitignore         Excluye el entorno local y artefactos de Python.
├── app.py             Carga el corpus y ejecuta ambas búsquedas.
├── compose.yaml       Levanta PostgreSQL con pgvector y un volumen persistente.
├── documents.json     Cinco fichas de soporte para comparar resultados.
├── requirements.txt   Dependencias de Python.
├── schema.sql         Tabla con texto, columna léxica generada y vector.
└── README.md          Instalación, configuración y comprobación.
```

## Limpieza

Para detener la demo y conservar los datos:

```bash
docker compose down
```

Para borrar también los datos de PostgreSQL, usá este comando solo si el volumen no tiene nada que quieras conservar:

```bash
docker compose down -v
```

Esto no borra el entorno virtual ni la caché local del modelo.

## Solución de problemas

- `port is already allocated`: cambiá `PG_PORT` por un puerto libre en `.env` y repetí el arranque.
- `password authentication failed for user "search_app"`: el volumen puede haber sido inicializado con otra contraseña. Restaurá la anterior en `.env` o, si es descartable, borrá el volumen con el paso de limpieza y cargá la base otra vez.
- `relation "documents" does not exist`: corré la carga antes de buscar y verificá que el puerto apunte a esta instancia.
- `ModuleNotFoundError: No module named 'sentence_transformers'`: activá el entorno virtual y repetí la instalación de las dependencias antes de ejecutar la app.

## Licencia

Dominio público ([The Unlicense](https://unlicense.org)). Podés usar, copiar, modificar, distribuir y vender este código, para lo que quieras, sin pedir permiso y sin nombrar al autor. Ver [LICENSE](LICENSE).

---

📖 Tutorial completo: https://danielsegovia.com/tutoriales/buscador-semantico-postgresql-pgvector/
