# AI Technical Interviewer

Proyecto web para realizar entrevistas tecnicas asistidas por Inteligencia Artificial. El sistema permite crear una entrevista, cargar el CV del candidato, generar preguntas, capturar respuestas por voz o llamada telefonica, evaluar las respuestas y generar un reporte final del candidato.

## De que trata el proyecto

Esta aplicacion funciona como un entrevistador tecnico. El usuario crea una entrevista para un candidato y un puesto especifico. Luego puede cargar documentos, iniciar la entrevista, responder preguntas y generar un informe final con puntaje, recomendacion, fortalezas, debilidades y detalle de respuestas.

Tambien incluye integracion con Twilio para realizar entrevistas por llamada telefonica. Durante la llamada, el sistema reproduce las preguntas, espera la respuesta del candidato, guarda la transcripcion y al finalizar genera el informe.

## Funcionalidades principales

- Crear entrevistas para candidatos.
- Cargar CV y documentos relacionados al puesto.
- Generar preguntas tecnicas.
- Capturar respuestas por voz.
- Transcribir respuestas.
- Evaluar respuestas del candidato.
- Generar reportes finales.
- Ver detalle de reportes guardados.
- Eliminar reportes guardados.
- Realizar entrevistas por llamada telefonica usando Twilio.

## Tecnologias utilizadas

### Frontend

- React
- Vite
- Tailwind CSS
- React Router DOM
- Lucide React

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- PostgreSQL
- Psycopg2
- Python Multipart

### Inteligencia Artificial y voz

- OpenAI
- LangChain
- LangGraph
- ChromaDB
- AssemblyAI para transcripcion de voz
- Cartesia para texto a voz
- Twilio para llamadas telefonicas

### Base de datos

- PostgreSQL
- Docker Compose para levantar la base de datos local

## Estructura del proyecto

```text
Mi_entrevistadro/
|-- backend/
|   |-- app/
|   |   |-- graph/          # Flujo de trabajo con LangGraph
|   |   |-- routes/         # Rutas principales de FastAPI
|   |   |-- schemas/        # Modelos de datos
|   |   |-- services/       # Servicios de IA, documentos, audio y RAG
|   |   |-- tools/          # Herramientas auxiliares
|   |   `-- vectorstore/    # Almacenamiento vectorial local
|   |-- sql/                # Scripts de base de datos
|   |-- uploads/            # Archivos cargados localmente
|   |-- requirements.txt    # Dependencias del backend
|   `-- .env.example        # Ejemplo de variables de entorno del backend
|-- frontend/
|   |-- src/
|   |   |-- api/            # Funciones para consumir el backend
|   |   |-- components/     # Componentes reutilizables
|   |   |-- pages/          # Pantallas principales
|   |   `-- styles/         # Estilos del frontend
|   |-- package.json        # Dependencias y scripts del frontend
|   `-- .env.example        # Ejemplo de variables de entorno del frontend
|-- docker-compose.yml      # Servicio local de PostgreSQL
|-- .gitignore
`-- README.md
```

## Requisitos antes de correr el proyecto

Instala lo siguiente en tu computadora:

- Python 3.11 o superior
- Node.js 18 o superior
- npm
- Docker Desktop, si deseas levantar PostgreSQL con Docker
- Git, si vas a subir el proyecto a GitHub
- Cuenta y credenciales de OpenAI
- Cuenta y API key de AssemblyAI
- Cuenta y API key de Cartesia
- Cuenta de Twilio, si usaras llamadas telefonicas
- Ngrok u otra URL publica, si usaras webhooks de Twilio en local

## Configurar variables de entorno

Antes de ejecutar el proyecto, crea los archivos `.env` a partir de los ejemplos.

### Backend

```bash
cd backend
copy .env.example .env
```

Edita `backend/.env` y coloca tus credenciales reales:

```text
OPENAI_API_KEY=tu_api_key
MODEL_NAME=gpt-4o-mini

ASSEMBLYAI_API_KEY=tu_api_key
CARTESIA_API_KEY=tu_api_key

TWILIO_ACCOUNT_SID=tu_account_sid
TWILIO_AUTH_TOKEN=tu_auth_token
TWILIO_PHONE_NUMBER=tu_numero_twilio
PUBLIC_BASE_URL=tu_url_publica_de_ngrok

DATABASE_URL=postgresql://postgres:postgres@localhost:5432/interviewer_db
VECTORSTORE_PATH=./app/vectorstore/chroma
```

### Frontend

```bash
cd frontend
copy .env.example .env
```

El archivo `frontend/.env` debe apuntar al backend local:

```text
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## Levantar la base de datos

Desde la raiz del proyecto:

```bash
docker compose up -d
```

Esto levanta PostgreSQL en:

```text
localhost:5432
```

Con estos datos por defecto:

```text
Usuario: postgres
Contrasena: postgres
Base de datos: interviewer_db
```

## Instalar y correr el backend

Desde la raiz del proyecto:

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

El backend queda disponible en:

```text
http://localhost:8000
```

La documentacion automatica de la API queda disponible en:

```text
http://localhost:8000/docs
```

## Instalar y correr el frontend

Abre otra terminal desde la raiz del proyecto:

```bash
cd frontend
npm install
npm run dev
```

El frontend queda disponible en:

```text
http://localhost:5173
```

## Uso general

1. Abre el frontend en `http://localhost:5173`.
2. Crea una entrevista.
3. Carga el CV del candidato.
4. Inicia la entrevista.
5. Responde las preguntas.
6. Genera el reporte final.
7. Revisa el detalle del reporte.
8. Si lo necesitas, elimina reportes desde la pantalla de reportes guardados.

## Uso con llamadas telefonicas de Twilio

Para usar llamadas telefonicas necesitas:

- Tener configuradas las credenciales de Twilio en `backend/.env`.
- Tener un numero de Twilio en `TWILIO_PHONE_NUMBER`.
- Tener una URL publica en `PUBLIC_BASE_URL`, por ejemplo una URL de Ngrok.
- Si tu cuenta de Twilio es trial, verificar el numero destino en Twilio antes de llamar.

Ejemplo con Ngrok:

```bash
ngrok http 8000
```

Luego copia la URL HTTPS generada por Ngrok y colocala en:

```text
PUBLIC_BASE_URL=https://tu-url-publica.ngrok-free.app
```

## Archivos que no se deben subir a GitHub

No subas archivos con datos privados:

- `backend/.env`
- `frontend/.env`
- `venv/`
- `.venv/`
- `node_modules/`
- Archivos de CVs, audios o documentos cargados en `backend/uploads/`
- Bases de datos locales
- Logs
- Llaves, certificados o tokens

El proyecto ya incluye un `.gitignore` para evitar subir esos archivos.

## Subir el proyecto a GitHub

Desde la raiz del proyecto:

```bash
git init
git add .
git status
git commit -m "Proyecto entrevistador tecnico IA"
git branch -M main
git remote add origin URL_DE_TU_REPOSITORIO
git push -u origin main
```

Antes de hacer commit, revisa con:

```bash
git status
```

Verifica que no aparezcan archivos `.env`, carpetas `venv`, `.venv`, `node_modules` ni archivos cargados por usuarios.

## Notas

- Los archivos `.env.example` si se pueden subir porque solo contienen ejemplos.
- Los archivos `.env` reales no deben subirse porque contienen credenciales.
- Para llamadas con Twilio trial, el numero destino debe estar verificado en la consola de Twilio.
