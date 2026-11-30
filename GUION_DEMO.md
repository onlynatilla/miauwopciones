# 🎬 Guion de demostración — Miauwopciones

**Duración objetivo:** 8 minutos.
**Formato:** grabación de pantalla con voz.
**Reparto:** Persona 1 (adopción), Persona 2 (refugio), Persona 3 (administrador).

---

## 1. Antes de grabar

### Credenciales

| Rol | Correo | Contraseña |
|---|---|---|
| Adoptante | `adoptante@miauwopciones.com` | `miauw123` |
| Refugio | `refugio@miauwopciones.com` | `miauw123` |
| Administrador | `admin@miauwopciones.com` | `admin123` |

### Checklist técnico

- [ ] La API responde en <http://127.0.0.1:8000/health>.
- [ ] La ventana **Miauwopciones** está abierta (430 × 880).
- [ ] Internet activo (las fotos de los gatos vienen de Unsplash).
- [ ] Notificaciones de Windows, Spotify y el celular silenciados.
- [ ] Terminal y navegador cerrados o fuera de la grabación.
- [ ] Micrófono probado y grabación de prueba de 10 segundos.
- [ ] Zoom de Windows al 100 % para que el texto se vea nítido.

### Estado ideal de la base

Para que la grabación salga exactamente como este guion, lo ideal es reiniciar la base demo antes de grabar. El procedimiento está en el **Anexo A** y hace un respaldo primero.

Si no quieres borrar nada, el guion también funciona: solo cambia la segunda solicitud de **Tofu** por **Canela** (ver **Plan B**).

### Grabación

- Graba con **OBS** o con **Win + G** (Barra de juegos).
- Captura la **ventana Miauwopciones**, no toda la pantalla, para que no se vean archivos personales.
- Resolución recomendada: 1080p, 30 fps.
- Mueve el mouse despacio y haz una pausa de un segundo después de cada clic.
- Si grabas por bloques, graba en orden: Persona 1 → Persona 2 → Persona 3. El estado de la base y de la sesión continúa entre bloques.

---

## 2. Reparto y tiempos

| Bloque | Quién | Tema | Tiempo |
|---|---|---|---|
| 1 | Persona 1 | Problema, login, catálogo, ficha y solicitud | 0:00 – 2:30 |
| 2 | Persona 2 | Panel del refugio, aprobar, rechazar y “Mis solicitudes” | 2:30 – 5:20 |
| 3 | Persona 3 | Panel de administración, mapa IoT, historial y cierre | 5:20 – 8:10 |

**Idea que debe quedar clara:** *solicitar → revisar → aprobar → localizar.*

---

## 3. Guion paso a paso

## 🟣 Persona 1 — “El problema y la solicitud” (0:00 – 2:30)

### 0:00 – 0:30 · Introducción

**Pantalla:** bienvenida de Miauwopciones.

> “Hola, somos [Nombre 1], [Nombre 2] y [Nombre 3]. Este es **Miauwopciones**, nuestro proyecto final: una aplicación de escritorio para adoptar gatos de forma responsable. El problema que resuelve es que las adopciones se pierden cuando el refugio y el adoptante no tienen un canal claro. Por eso dividimos la solución en tres momentos: **solicitar, revisar y hacer seguimiento**. Está hecha con Python, FastAPI, SQLite, Flet, httpx y Pydantic.”

### 0:30 – 1:00 · Entrar como adoptante

1. Clic en **Iniciar sesión** (botón principal de la bienvenida).
2. En **Correo electrónico** escribe `adoptante@miauwopciones.com`.
3. En **Contraseña** escribe `miauw123`.
4. Clic en **Ingresar**.

> “Entramos como adoptante. La app maneja tres roles: adoptante, refugio y administrador. Cada rol ve solamente lo que le corresponde.”

### 1:00 – 1:40 · Catálogo y ficha

5. En el catálogo, escribe `Michi` en **Buscar por nombre, raza o refugio**.
6. Clic sobre la tarjeta de **Michi**.

> “El catálogo se alimenta de la API y permite buscar por nombre, raza o refugio. También tiene filtro por sexo. Al tocar una tarjeta se abre la ficha del gatito.”

7. Baja hasta el final de la ficha. Señala la foto, la edad, el sexo, la raza, los chips de **Vacunado** y **Esterilizado**, la historia y el refugio.

> “Aquí vemos la historia del gato, su edad, si está vacunado y esterilizado, y el refugio responsable. La app recuerda que adoptar es un compromiso de por vida.”

### 1:40 – 2:30 · Enviar la solicitud

8. Clic en **Adoptar / Adquirir** (botón inferior de la ficha).
9. En el diálogo **Solicitar adopción**, clic en **Mensaje para el refugio (opcional)** y escribe:

   > “Vivo en un apartamento con espacio seguro y puedo dedicarle tiempo todos los días.”

10. Clic en **Enviar solicitud**.
11. Espera el mensaje verde: **“¡Solicitud enviada para Michi! El refugio revisará tu mensaje.”**

> “Al enviar, el gato pasa a **En proceso** y la solicitud llega al panel del refugio. Eso evita que dos personas avancen al mismo tiempo sin control. La solicitud ya está en el panel del refugio; ahora [Nombre 2] les muestra cómo se revisa.”

**Termina dejando la app en el catálogo, con la sesión de adoptante abierta.**

---

## 🟠 Persona 2 — “El refugio revisa y decide” (2:30 – 5:20)

### 2:30 – 3:10 · Entrar como refugio

1. Clic en el ícono rojo de salida en la esquina superior derecha del catálogo (tooltip **Cerrar sesión**).
2. Inicia sesión con `refugio@miauwopciones.com` y `miauw123`.
3. Clic en **Ingresar**.
4. En el catálogo, clic en **Panel del refugio**.

> “Ahora entramos como **Refugio Patitas Felices**. El refugio solo ve las solicitudes de sus propios gatos, no las de otros refugios.”

5. Señala las métricas **Pendientes**, **Aprobadas** y **Gatitos activos**, el filtro **Filtrar solicitudes** y las tarjetas.

> “El panel resume el trabajo del refugio. Cada tarjeta muestra el gato, el adoptante, el mensaje y la fecha de la solicitud.”

### 3:10 – 4:00 · Aprobar una adopción

6. Verifica que el filtro esté en **Todas**.
7. Busca la tarjeta de **Michi** y clic en **Aprobar** (parte inferior de la tarjeta).
8. En el diálogo **Aprobar adopción**, clic en **Sí, aprobar**.
9. Espera el mensaje **“¡Adopción aprobada!”**.

> “Al aprobar, el gato pasa a **Adoptado** y se rechazan automáticamente las otras solicitudes pendientes de ese mismo gato. Así garantizamos que solo una familia lo adopte.”

### 4:00 – 4:50 · Rechazar otra solicitud

10. Busca la otra solicitud pendiente: **Tofu** si reiniciaste la base, o **Canela** si no la reiniciaste.
11. Clic en **Rechazar**.
12. En el diálogo **Rechazar solicitud**, clic en **Sí, rechazar**.
13. Espera el mensaje **“Solicitud rechazada.”**

> “Si rechazamos, el gato vuelve al catálogo cuando ya no quedan solicitudes pendientes. Y la decisión queda auditada: se guarda **quién** la revisó y **cuándo**.”

14. Abre **Filtrar solicitudes** y muestra **Pendientes** (vacío), luego **Aprobadas** (Michi) y **Rechazadas** (la otra).
15. Vuelve el filtro a **Todas**.

> “El filtro permite consultar el historial por estado. Las bases creadas en semanas anteriores reciben estas columnas de auditoría automáticamente, sin perder datos.”

### 4:50 – 5:20 · El adoptante ve la respuesta

16. Clic en la flecha de volver (esquina superior izquierda) para regresar al catálogo.
17. Clic en el ícono rojo de salida (esquina superior derecha).
18. Inicia sesión otra vez como adoptante: `adoptante@miauwopciones.com` / `miauw123`.
19. Clic en **Mis solicitudes**.
20. Señala el resumen y las tarjetas: **Michi · Aprobada** y **Tofu/Canela · Rechazada**.

> “El adoptante no tiene que llamar: aquí ve si su solicitud fue aprobada o rechazada, con la fecha de revisión. Con esto cerramos el ciclo de revisión. Ahora [Nombre 3] les muestra el panel del administrador y el mapa de los gatos adoptados.”

**Termina dejando la app en “Mis solicitudes”, con la sesión de adoptante abierta.**

---

## 🟢 Persona 3 — “Panel de administración, mapa e IoT” (5:20 – 8:10)

### 5:20 – 5:50 · Entrar como administrador

1. Clic en la flecha de volver para regresar al catálogo.
2. Clic en el ícono rojo de salida.
3. Inicia sesión con `admin@miauwopciones.com` y `admin123`.
4. Clic en **Ingresar**.
5. En el catálogo aparecen dos botones: **Panel del refugio** y **Panel de administración**. Clic en **Panel de administración** (el segundo).

> “El administrador es el rol con más permisos. Ve todo el sistema para supervisar, no para decidir adopciones. Ojo: en el catálogo hay dos botones parecidos; entramos al **Panel de administración**.”

### 5:50 – 6:40 · Resumen y datos del sistema

6. El panel abre en la pestaña **Resumen**. Señala las métricas: **Usuarios 3**, **Refugios 1**, **Gatos 8**, **Adoptados 4**, **Pendientes 0** y **Collares 3**.
7. Señala la lista **Gatitos adoptados con collar**: Miso, Pelusa y Chocolate.

> “En una sola pantalla tenemos usuarios, refugios, gatos, solicitudes y collares activos. Los gatos con collar son los que después vamos a ubicar en el mapa.”

8. Clic en la pestaña **Datos**.
9. Baja y muestra las secciones **Usuarios**, **Refugios**, **Gatitos** y **Solicitudes**.

> “La pestaña Datos es la auditoría del sistema: qué usuarios existen, cuántos gatos publicó cada refugio, en qué estado está cada gato y cada solicitud. Por ejemplo, Michi aparece como adoptado, pero no tiene collar; por eso no sale en el mapa.”

### 6:40 – 7:40 · Mapa e IoT

10. Clic en la pestaña **Mapa IoT**.
11. Señala los tres marcadores 🐾 y sus nombres: **Miso**, **Pelusa** y **Chocolate**.

> “Este es el mapa de los gatos adoptados. Es un mapa esquemático hecho con Flet: no depende de internet ni de Google Maps. Convertimos la latitud y la longitud en posiciones dentro del lienzo.”

12. Clic sobre el marcador de **Pelusa**.
13. Lee la tarjeta **Pelusa · última ubicación**: adoptante, refugio, coordenadas, precisión, batería, estado y fecha.

> “Cada gato adoptado lleva un collar IoT simulado. El collar reporta latitud, longitud, precisión y batería. Aquí vemos la última lectura.”

14. Clic en **Ver historial**.
15. Muestra el diálogo **Historial de Pelusa** y sus filas con fecha, coordenadas y precisión.
16. Clic en **Cerrar**.

> “Cada lectura se guarda en la tabla de ubicaciones, así que podemos ver el recorrido, no solo el último punto.”

17. Clic en **Simular lectura**. Espera a que el marcador se mueva y cambien la batería y la hora.
18. Clic otra vez en **Simular lectura**.
19. Opcional: clic en el ícono circular de actualizar (esquina superior derecha, tooltip **Actualizar panel**).

> “En un collar real, este endpoint recibiría los datos por la red. Aquí lo simulamos con un botón para la demo: la API mueve un poco las coordenadas y guarda una lectura nueva. El endpoint es `POST /iot/ubicacion`; el botón usa `POST /iot/simular`.”

### 7:40 – 8:10 · Cierre

20. Deja visible el **Mapa IoT** con los tres marcadores.

> “Así queda el ciclo completo: el adoptante **solicita**, el refugio **revisa y decide**, y el administrador puede **ubicar** a los gatos ya adoptados. Todo con una API en FastAPI, base de datos SQLite y una interfaz en Flet.”

**Cierre sugerido entre los tres:**

- Persona 1: “Solicitar.”
- Persona 2: “Revisar y decidir.”
- Persona 3: “Hacer seguimiento.”
- Todos: “**Miauwopciones: adopta, no compres.**”

---

## 4. Plan de grabación y edición

### Opción A — Una sola toma (recomendada)

Una persona graba la pantalla y las tres hablan por turnos. Es la opción más fácil de editar y garantiza que el estado de la app no se rompa entre bloques.

### Opción B — Tres clips separados

Graba en este orden y respeta el estado final de cada bloque:

| Clip | Empieza en | Termina en |
|---|---|---|
| 1 | Bienvenida | Catálogo, sesión de adoptante |
| 2 | Catálogo, sesión de adoptante | “Mis solicitudes”, sesión de adoptante |
| 3 | “Mis solicitudes”, sesión de adoptante | Mapa IoT, sesión de admin |

Une los clips con **Clipchamp** (viene con Windows) o **CapCut**. Agrega al inicio un título con el nombre del proyecto y los tres nombres.

### Consejos de edición

- Recorta los silencios largos y los errores.
- Si un clic no se entiende, agrega un texto pequeño: “Clic en Aprobar”.
- No pongas música fuerte; la voz debe entenderse.
- Exporta en 1080p.

---

## 5. Plan B (si algo sale distinto)

| Problema | Solución rápida |
|---|---|
| El panel del refugio no muestra solicitudes | La Persona 1 no envió la solicitud o ya se procesó. Envía una nueva como adoptante a **Luna**, **Canela** o **Bigotes** y pulsa el ícono de actualizar del panel. |
| El gato elegido ya está adoptado | Usa otro gato disponible: **Luna**, **Canela** o **Bigotes**. |
| En “Mis solicitudes” hay una solicitud pendiente de Tofu | Es la solicitud de prueba del seed. En el panel del refugio, recházala junto con la otra; así el estado final queda limpio. |
| El mapa del admin aparece vacío | Confirma que entraste con el rol **admin** y pulsa **Actualizar panel**. Si sigue vacío, reinicia la base con el Anexo A. |
| Error de conexión con la API | Verifica <http://127.0.0.1:8000/health>. Si no responde, reinicia la API. |
| Las fotos no cargan | Revisa el internet. Si falla, la app muestra un emoji de gato; puedes continuar. |
| Necesitas repetir una toma | Lo más seguro es reiniciar la base con el Anexo A y volver a grabar desde la Persona 1. |

---

## Anexo A — Reiniciar la base demo (con respaldo)

> **Advertencia:** esto borra los datos actuales de demostración, pero primero crea un respaldo `miauwopciones.backup.db`. Úsalo solo antes de grabar.

Abre **PowerShell** y ejecuta:

```powershell
cd C:\Users\klums\Downloads\miauwopciones

# 1) Cerrar la app y la API
Get-Process -Name flet -ErrorAction SilentlyContinue | Stop-Process -Force
Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
  Where-Object { $_.CommandLine -match 'app\.main|uvicorn' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep -Seconds 1

# 2) Respaldar y borrar la base
Copy-Item .\miauwopciones.db .\miauwopciones.backup.db -Force
Remove-Item .\miauwopciones.db -Force

# 3) Iniciar la API (crea la base y los datos demo)
Start-Process python -ArgumentList '-m','uvicorn','app.servidor_api:app','--host','127.0.0.1','--port','8000' -WorkingDirectory 'C:\Users\klums\Downloads\miauwopciones'
Start-Sleep -Seconds 3
Invoke-RestMethod http://127.0.0.1:8000/health

# 4) Abrir la app
Start-Process python -ArgumentList '-m','app.main' -WorkingDirectory 'C:\Users\klums\Downloads\miauwopciones'
```

Después del reinicio, la base queda así:

- **Tofu** con una solicitud pendiente (para el rechazo).
- **Miso, Pelusa y Chocolate** adoptados y con collar IoT.
- **Michi, Luna, Canela y Bigotes** disponibles.
- Usuarios demo con las mismas contraseñas.

### Restaurar el respaldo (después de grabar)

```powershell
cd C:\Users\klums\Downloads\miauwopciones
Get-Process -Name flet -ErrorAction SilentlyContinue | Stop-Process -Force
Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
  Where-Object { $_.CommandLine -match 'app\.main|uvicorn' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Copy-Item .\miauwopciones.backup.db .\miauwopciones.db -Force
# Vuelve a iniciar la API y la app con los comandos del paso 3 y 4.
```

---

## 6. Dónde está cada cosa en el README

| Tema | Sección del README |
|---|---|
| Descripción general y stack | Inicio, bajo `# 🐾 Miauwopciones` |
| Semana 1 | **✅ Alcance de la Semana 1** |
| Semana 2 | **✅ Alcance de la Semana 2** |
| Semana 3 | **✅ Alcance de la Semana 3** |
| Estructura de archivos | **🏗️ Arquitectura → Estructura del proyecto** |
| Credenciales | **🔑 Credenciales demo** |
| Endpoints | **🔌 Endpoints principales** |
| Pruebas con curl | **### Ejemplo rápido con curl** |
| Flujo de la demo | **🧪 Flujo de prueba sugerido** (pasos 12–16 para el admin) |
| Decisiones técnicas | **🧠 Decisiones técnicas** |
| Problemas frecuentes | **🛠️ Solución de problemas** |
