# 🐾 Miauwopciones

Aplicación móvil de adopción responsable de gatitos. En la **Semana 1 · MVP**
se construyó la arquitectura por capas, SQLite, el registro/login, el catálogo,
la publicación de gatitos y la solicitud de adopción. La **Semana 2** añade el
panel del refugio (solicitudes recibidas con aprobación/rechazo) y la vista
**Mis solicitudes**. La **Semana 3** cierra el proyecto con un **panel de
administración**, un **mapa esquemático** de gatos adoptados y **collares IoT
simulados** que reportan su ubicación.

> **Stack:** Python · FastAPI · SQLite · Flet · httpx · Pydantic.

---

## ✅ Alcance de la Semana 3

- [x] Panel de administración con datos de usuarios, refugios, gatos y solicitudes.
- [x] Mapa esquemático **offline** con la ubicación de los gatos adoptados.
- [x] Collares IoT simulados: `POST /iot/ubicacion` guarda latitud, longitud, batería y precisión.
- [x] Historial de ubicaciones por gato (últimas 100 lecturas).
- [x] Botón **Simular lectura** para mover un collar y ver el cambio en el mapa.
- [x] Tres gatos adoptados de demostración con collar y coordenadas en Bogotá.
- [x] Acceso al panel desde el catálogo, visible solo para el rol **admin**.
- [x] Migración automática: las bases de Semanas 1 y 2 reciben las tablas IoT sin perder datos.

---

## ✅ Alcance de la Semana 2

- [x] Panel del refugio con resumen de gatitos y solicitudes.
- [x] Listado de solicitudes recibidas con filtro por estado (pendiente, aprobada, rechazada).
- [x] Aprobación y rechazo con diálogo de confirmación.
- [x] Al aprobar: gatito «adoptado» y demás solicitudes pendientes rechazadas.
- [x] Al rechazar: gatito de vuelta al catálogo si no quedan solicitudes pendientes.
- [x] Auditoría de la decisión (`revisado_en`, `revisado_por`).
- [x] Vista **Mis solicitudes** para el adoptante, con el estado actualizado.
- [x] Migración automática de bases creadas en la Semana 1 (sin borrar datos).
- [x] Accesos rápidos en el catálogo según el rol del usuario.

---

## ✅ Alcance de la Semana 1

- [x] Arquitectura modular por capas (vistas → controladores → API → rutas → modelos → BD).
- [x] Base de datos `miauwopciones.db` con creación automática de tablas e índices.
- [x] Registro y login con contraseñas hasheadas (PBKDF2 + sal) y tokens de sesión.
- [x] Roles: **adoptante**, **refugio** y **admin**.
- [x] Catálogo de gatitos con búsqueda y filtro por sexo.
- [x] Ficha detallada del gatito.
- [x] Publicación de gatitos (solo refugios/admin).
- [x] Solicitud de adopción con mensaje y cambio automático a «En proceso».
- [x] Datos demo para probar la app desde el primer arranque.
- [x] Documentación interactiva de la API en `/docs`.

---

## 🏗️ Arquitectura

```text
Vistas Flet  ──>  Controladores httpx  ──>  API FastAPI  ──>  Rutas  ──>  Modelos Pydantic
                                                    │
                                                    └──>  SQLite (miauwopciones.db)
```

| Capa | Carpeta | Responsabilidad |
|---|---|---|
| Presentación | `app/vistas/` | Pantallas Flet y componentes visuales. No conocen SQL. |
| Controladores | `app/controladores/` | Clientes HTTP (`httpx`); traducen errores a mensajes para la UI. |
| API | `app/rutas/` | Endpoints, validación de token/roles y reglas del MVP. |
| Modelos | `app/modelos/` | Esquemas Pydantic de entrada/salida. |
| Persistencia | `app/bd/` | Conexión SQLite, esquema y datos demo. |
| Configuración | `app/config.py` | URL de la API, timeout, branding y paleta. |
| Seguridad | `app/seguridad.py` | Hash de contraseñas, tokens y fechas. |

### Estructura del proyecto

```text
miauwopciones/
├── app/
│   ├── bd/
│   │   ├── __init__.py
│   │   └── conexion.py            # Conexión, tablas, índices, migración y datos demo
│   ├── modelos/
│   │   ├── __init__.py
│   │   ├── usuario.py             # Usuarios, roles, registro y login
│   │   ├── gato.py                # Gatitos y adopciones
│   │   └── admin.py               # Panel admin, IoT y ubicaciones
│   ├── rutas/
│   │   ├── __init__.py
│   │   ├── usuarios.py            # /registro, /login, /logout, /usuarios
│   │   ├── gatos.py               # /gatos, adopciones, decisiones y /refugio/resumen
│   │   └── admin.py               # /admin/panel, /admin/ubicaciones y /iot/*
│   ├── controladores/
│   │   ├── __init__.py
│   │   ├── cliente_api.py         # Cliente httpx compartido + ErrorApi
│   │   ├── auth_ctrl.py           # Registro, login, logout, usuarios
│   │   ├── gatos_ctrl.py          # Catálogo, publicación y solicitudes
│   │   ├── adopciones_ctrl.py     # Solicitudes recibidas/mías y decisiones
│   │   └── admin_ctrl.py          # Panel admin, historial y simulación IoT
│   ├── vistas/
│   │   ├── __init__.py
│   │   ├── componentes.py         # Estilos, tarjetas, chips y ayudas visuales
│   │   ├── bienvenida.py          # Splash / branding
│   │   ├── login.py               # Inicio de sesión
│   │   ├── registro.py            # Registro de adoptante o refugio
│   │   ├── catalogo.py            # Lista de gatitos + accesos por rol
│   │   ├── detalle_gato.py        # Ficha + botón Adoptar/Adquirir
│   │   ├── registrar_gato.py      # Alta de un gatito
│   │   ├── panel_refugio.py       # Solicitudes recibidas + aprobar/rechazar
│   │   ├── mis_solicitudes.py     # Estado de las solicitudes del adoptante
│   │   └── admin_panel.py         # Datos del sistema + mapa + IoT
│   ├── __init__.py
│   ├── config.py                  # URL_BASE, timeout y paleta
│   ├── seguridad.py               # Hash, tokens y fechas
│   ├── servidor_api.py            # App FastAPI + CORS + lifespan
│   └── main.py                    # Punto de entrada Flet y callbacks 1:1
├── requirements.txt
├── README.md
└── .gitignore
```

---

## 🚀 Instalación y ejecución

### 1. Requisitos

- Python **3.10 o superior** (probado con Python 3.15).
- Windows, macOS o Linux.

### 2. Crear el entorno virtual e instalar dependencias

**Windows (PowerShell):**

```powershell
cd miauwopciones
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**

```bash
cd miauwopciones
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Terminal 1 — iniciar la API

```bash
uvicorn app.servidor_api:app --reload --port 8000
```

La primera ejecución crea `miauwopciones.db`, todas las tablas y los datos demo.

- API: <http://127.0.0.1:8000>
- Documentación interactiva: <http://127.0.0.1:8000/docs>
- Salud: <http://127.0.0.1:8000/health>

### 4. Terminal 2 — iniciar la app Flet

```bash
python app/main.py
```

Equivalente (recomendado si tienes problemas de rutas de importación):

```bash
python -m app.main
```

También puedes usar la CLI de Flet si la tienes disponible: `flet run app/main.py`.

> La app Flet **no** abre la base de datos directamente: consume la API en
> `http://127.0.0.1:8000` (configurable en `app/config.py`).

---

## 🔑 Credenciales demo

| Rol | Correo | Contraseña |
|---|---|---|
| Adoptante | `adoptante@miauwopciones.com` | `miauw123` |
| Refugio | `refugio@miauwopciones.com` | `miauw123` |
| Admin | `admin@miauwopciones.com` | `admin123` |

El refugio demo tiene 5 gatitos publicados y **Tofu** llega con una solicitud
pendiente de Ana Adoptante para que el panel tenga contenido desde el primer
arranque. Además, **Miso, Pelusa y Chocolate** son gatos adoptados con collar
IoT y aparecen en el mapa del administrador. También puedes crear cuentas
nuevas desde la pantalla de registro y explorar el catálogo sin iniciar sesión.

Para ver el mapa entra como **admin@miauwopciones.com / admin123** y pulsa
**Panel de administración** en el catálogo.

> Si tu base de datos viene de la Semana 1, se migra automáticamente al iniciar
> la API. La solicitud demo nueva solo aparece en bases creadas desde cero; en
> una base antigua puedes crear una solicitud nueva desde el catálogo.

---

## 🔌 Endpoints principales

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| `POST` | `/registro` | — | Crea adoptante/refugio y devuelve token. |
| `POST` | `/login` | — | Devuelve token + perfil. |
| `POST` | `/logout` | Bearer | Invalida el token actual. |
| `GET` | `/usuarios` | Bearer | Lista usuarios (filtro `?rol=`). |
| `GET` | `/usuarios/yo` | Bearer | Perfil autenticado. |
| `GET` | `/gatos` | — | Catálogo con filtros `estado`, `sexo`, `buscar`, `refugio_id`. |
| `GET` | `/gatos/{id}` | — | Ficha del gatito. |
| `POST` | `/gatos` | Refugio/Admin | Publica un gatito. |
| `POST` | `/gatos/{id}/adoptar` | Adoptante | Crea la solicitud y pone el gatito «En proceso». |
| `GET` | `/adopciones/mias` | Bearer | Solicitudes del adoptante. |
| `GET` | `/adopciones/recibidas` | Refugio/Admin | Solicitudes de los gatitos propios (filtro `?estado=`). |
| `PATCH` | `/adopciones/{id}/aprobar` | Refugio/Admin | Aprueba y marca el gatito como adoptado. |
| `PATCH` | `/adopciones/{id}/rechazar` | Refugio/Admin | Rechaza y libera el gatito si no hay más pendientes. |
| `GET` | `/refugio/resumen` | Refugio/Admin | Contadores de gatitos y solicitudes. |
| `GET` | `/admin/panel` | Admin | Usuarios, refugios, gatos, solicitudes e IoT. |
| `GET` | `/admin/ubicaciones/{gato_id}` | Admin | Historial de coordenadas de un gato. |
| `POST` | `/iot/ubicacion` | Bearer | Reportar lat/lon del collar (dueño, refugio o admin). |
| `POST` | `/iot/simular?gato_id=` | Admin | Generar una lectura nueva (todos o un gato). |

### Ejemplo rápido con curl

```bash
# 1) Login
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"adoptante@miauwopciones.com\",\"password\":\"miauw123\"}"

# 2) Catálogo
curl http://127.0.0.1:8000/gatos

# 3) Adoptar (reemplaza <TOKEN> y <ID>)
curl -X POST http://127.0.0.1:8000/gatos/<ID>/adoptar \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d "{\"mensaje\":\"Tengo un hogar seguro y mucho amor para dar.\"}"

# 4) Panel del refugio (token de refugio) y aprobación
curl http://127.0.0.1:8000/adopciones/recibidas \
  -H "Authorization: Bearer <TOKEN_REFUGIO>"
curl -X PATCH http://127.0.0.1:8000/adopciones/<ID>/aprobar \
  -H "Authorization: Bearer <TOKEN_REFUGIO>"

# 5) Panel del administrador y simulación IoT
curl http://127.0.0.1:8000/admin/panel -H "Authorization: Bearer <TOKEN_ADMIN>"
curl -X POST http://127.0.0.1:8000/iot/simular \
  -H "Authorization: Bearer <TOKEN_ADMIN>"

# 6) Reportar una ubicación desde un collar simulado
curl -X POST http://127.0.0.1:8000/iot/ubicacion \
  -H "Authorization: Bearer <TOKEN_ADMIN>" \
  -H "Content-Type: application/json" \
  -d "{\"dispositivo_id\":\"Collar-MISO-001\",\"lat\":4.72,\"lon\":-74.06,\"bateria\":55}"
```

---

## 🧪 Flujo de prueba sugerido (demostración para el profesor)

1. Abre la app y entra como **adoptante** demo.
2. Pulsa **Mis solicitudes**: verás la solicitud pendiente de **Tofu**.
3. Vuelve al catálogo, abre la ficha de **Michi** y pulsa **Adoptar / Adquirir**.
4. Escribe un mensaje y envía la solicitud (el gatito pasa a **En proceso**).
5. Vuelve a **Mis solicitudes** y verifica que aparecen las dos solicitudes.
6. Cierra sesión y entra como **refugio** demo.
7. Pulsa **Panel del refugio**: observa las tarjetas de resumen y la solicitud
   de Tofu en estado **Pendiente**.
8. Filtra por **Pendientes**, **Aprobadas** y **Rechazadas** para probar el filtro.
9. Pulsa **Aprobar** en Tofu y confirma: el estado pasa a **Aprobada**, Tofu
   queda **Adoptado** y el contador de pendientes baja a cero.
10. Publica un gatito nuevo, solicítalo desde la cuenta adoptante y pulsa
    **Rechazar** en el panel: el gatito vuelve a **Disponible** en el catálogo.
11. Cierra sesión, entra como adoptante y abre **Mis solicitudes**: los estados
    **Aprobada** y **Rechazada** ya son visibles.
12. Cierra sesión y entra como **admin@miauwopciones.com / admin123**.
13. Pulsa **Panel de administración**: mira los contadores y la pestaña **Datos**.
14. Abre la pestaña **Mapa IoT**: verás a Miso, Pelusa y Chocolate con sus collares.
15. Pulsa un marcador para ver coordenadas, batería, precisión y **Ver historial**.
16. Pulsa **Simular lectura**: el marcador se mueve y el historial crece.

Para reiniciar todo: cierra la API, elimina `miauwopciones.db` y vuelve a iniciar
(se recrea con los datos demo, la solicitud pendiente de Tofu y los tres collares IoT).

---

## 📱 Probar en un celular

1. Conecta el celular y la computadora a la misma red Wi-Fi.
2. Inicia la API escuchando en toda la red:

   ```bash
   uvicorn app.servidor_api:app --host 0.0.0.0 --port 8000
   ```

3. Averigua la IP local de tu PC (`ipconfig` en Windows).
4. Define la URL antes de abrir la app:

   **Windows (PowerShell):**
   ```powershell
   $env:MIAUW_API_URL="http://192.168.1.20:8000"
   python app/main.py
   ```

   **macOS / Linux:**
   ```bash
   export MIAUW_API_URL="http://192.168.1.20:8000"
   python app/main.py
   ```

5. Si usas Flet en Android/iOS, compila o ejecuta con la CLI (`flet run --android`
   o `flet build apk`) usando la misma variable de entorno.

---

## 🧠 Decisiones técnicas

- **SQLite + `sqlite3`**: cero configuración, ideal para el MVP. El acceso se
  centraliza en `app/bd/conexion.py` con context manager (commit/rollback).
- **Contraseñas**: PBKDF2-HMAC-SHA256 con 120 000 iteraciones y sal aleatoria;
  nunca se devuelve el hash en la API.
- **Sesiones por token**: tokens opacos guardados en la tabla `sesiones`, lo que
  permite invalidarlos con `/logout` sin depender de JWT.
- **httpx síncrono**: suficiente para el MVP de escritorio/móvil y mantiene las
  vistas simples; el cliente está aislado para migrar a `AsyncClient` después.
- **Navegación centralizada**: `main.py` inyecta callbacks explícitos en cada
  vista (sin imports cruzados entre pantallas).
- **Estados del gatito**: `disponible → en_proceso → adoptado`; la solicitud
  usa una actualización condicional para evitar dos adopciones simultáneas.
- **Decisión atómica**: aprobar/rechazar se hace en una sola transacción; se
  guarda `revisado_en` y `revisado_por` para auditar quién decidió y cuándo.
- **Migraciones ligeras**: `PRAGMA table_info` + `ALTER TABLE` permiten
  agregar columnas a una base de la Semana 1 sin perder sus datos.
- **Panel separado del catálogo**: las adopciones viven en `adopciones_ctrl.py`
  y sus pantallas en `panel_refugio.py` / `mis_solicitudes.py`, manteniendo
  las vistas desacopladas entre sí.
- **IoT simulado**: un collar es solo una fila en `dispositivos_iot`; cada lectura
  se guarda en `ubicaciones_iot`. No se necesita hardware ni MQTT para la demo.
- **Mapa offline**: se dibuja con `ft.Stack` y se normalizan lat/lon dentro del
  lienzo, así que funciona sin internet ni servicios de mapas externos.
- **Permisos IoT**: admin y refugio reportan sus propios collares; un adoptante
  solo puede reportar el collar del gato que adoptó.

---

## 🗺️ Próximas semanas (roadmap)

- [x] Semana 2: panel del refugio con solicitudes recibidas y aprobación/rechazo.
- [x] Semana 3: panel de administración, mapa de gatos adoptados e IoT simulado.
- [ ] Semana 4: favoritos, filtros avanzados, subida real de fotos y perfil editable.
- [ ] Semana 5: notificaciones, integración IoT real (MQTT) y build APK.

---

## 🛠️ Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| «No se pudo conectar con la API» | La API no está corriendo o cambió el puerto. | Verifica la terminal 1 y `URL_BASE` en `app/config.py`. |
| «Correo o contraseña incorrectos» | Credenciales demo mal escritas. | Usa exactamente las de la tabla de credenciales. |
| El catálogo aparece vacío | Base de datos borrada o datos demo eliminados. | Elimina `miauwopciones.db` y reinicia la API. |
| Error al importar módulos | Ejecutaste desde otra carpeta. | Ejecuta los comandos desde la raíz `miauwopciones/`. |
| Flet abre en blanco | Versión incompatible. | Usa `pip install -r requirements.txt` (Flet 0.25.x). |
| El mapa del admin aparece vacío | Entraste con otro rol o la BD es anterior. | Entra como `admin@miauwopciones.com` y reinicia la API para sembrar los collares demo. |

---

Hecho con 🐾 y cariño para que cada gatito encuentre su hogar.
