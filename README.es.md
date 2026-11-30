<p align="center">
  <img src="docs/banner.png" alt="CleanYourMail — tu bandeja de entrada, sin el ruido" width="100%">
</p>

<p align="center">
  <a href="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml"><img src="https://github.com/jparedesDS/cleanyourmail-app/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <img src="https://img.shields.io/badge/license-MIT-b9f36a?labelColor=08110d" alt="MIT">
  <img src="https://img.shields.io/badge/python-3.12%2B-b9f36a?labelColor=08110d" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/windows-10%2F11%20x64-b9f36a?labelColor=08110d" alt="Windows 10/11 x64">
  <img src="https://img.shields.io/badge/local--by--default-opt%20in%20feedback-b9f36a?labelColor=08110d" alt="Local por defecto; feedback opcional">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <b>Español</b> ·
  <a href="README.pt-BR.md">Português (BR)</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.zh-TW.md">繁體中文</a> ·
  <a href="README.ko.md">한국어</a>
</p>

# App de CleanYourMail

**Tu bandeja de entrada, sin el ruido — como app nativa para Windows.** CleanYourMail app es una
interfaz PySide6 para la CLI de [CleanYourMail](https://github.com/jparedesDS/cleanyourmail). Te
guía para conectar un buzón, elegir qué limpiar, revisar un plan reversible y deshacerlo.

Sin navegador, sin servidor local, sin cuenta, sin telemetría, sin cuerpos de mensaje y sin borrado
permanente. La app solo contacta la fuente pública de releases de GitHub (para actualizaciones) y el
Worker de feedback (solo tras pulsar Enviar y aceptar el consentimiento).

> **Estado:** `0.7.0` es la versión early-MVP actual para Windows. Incluye el sidecar congelado de
> la CLI de CleanYourMail `2.0.1` y analiza toda la bandeja de entrada, sin el límite de 365 días,
> en lotes de los 5 remitentes más grandes. Las actualizaciones automáticas se mantienen: la app
> instalada consulta la release pública de GitHub, verifica el SHA-256 del instalador e instala tras
> una confirmación. Gmail funciona; Outlook.com y Hotmail funcionan con Microsoft Graph; Microsoft
> 365 es condicional. Consulta el [estado de los proveedores](#provider-status).

## Descarga

[CleanYourMail app 0.7.0 para Windows 10/11 x64](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)
es un instalador por usuario que incluye el sidecar fijado de la CLI de CleanYourMail `2.0.1` y no
necesita permisos de administrador.

El instalador 0.7.0 no tiene firma de código. Es posible que Windows SmartScreen muestre un aviso
de «Editor desconocido» al iniciarlo por primera vez: elige **Más información** y luego **Ejecutar de
todas formas**, y compara el SHA-256 publicado en la versión con el de `CleanYourMail-Setup-0.7.0.exe`:

```powershell
Get-FileHash .\CleanYourMail-Setup-0.7.0.exe -Algorithm SHA256
```

La versión también publica un archivo `.sha256` con el formato `HASH  filename`.

## Actualizaciones automáticas

La app instalada consulta la [release pública de GitHub](https://github.com/jparedesDS/cleanyourmail-app/releases/latest)
como máximo cada seis horas, y el botón **Actualizaciones** de la cabecera consulta a demanda. La
petición identifica la versión de la app y tu IP ante GitHub; no envía datos de cuenta, del buzón ni
tokens.

Cuando hay una versión nueva, un aviso ofrece **Instalar actualización** y **Más tarde**. **Instalar
actualización** pide una confirmación. Después la app descarga el `CleanYourMail-Setup-<version>.exe`
exacto y su `.sha256` por HTTPS, verifica el SHA-256 antes de ejecutar nada, se cierra, ejecuta el
instalador en silencio para el usuario actual y vuelve a abrir la nueva versión.

Una actualización fallida nunca entra en bucle ni se instala mientras la app sigue en ejecución.
Si falla una comprobación automática, no se muestra nada;
pulsa **Actualizaciones** para intentarlo a mano. Si falla una comprobación manual, aparece un mensaje
localizado con **Abrir GitHub**. Si a la release le falta un instalador o un checksum válido, el aviso
ofrece **Abrir GitHub** en lugar de **Instalar actualización**. Si falla la descarga, la verificación
o el hash, aparece un error localizado con **Instalar actualización** para reintentar y **Abrir
GitHub** para la página de la release. Si el asistente de actualización no puede iniciarse, la app
sigue abierta y el aviso ofrece **Abrir GitHub**. Si el instalador se inicia pero falla, el asistente
vuelve a abrir la app anterior; no queda un aviso de error guardado, así que usa **Actualizaciones**
para reintentar o abre la página de la release a mano.

El instalador 0.7.0 no tiene firma de código, así que SmartScreen puede avisar durante la
actualización igual que al ejecutarlo a mano: elige **Más información** y luego **Ejecutar de todas
formas**. El SHA-256 demuestra que la descarga está íntegra, no quién la publicó; la firma de código
es el siguiente paso de seguridad. Si la instalación automática no está disponible (por ejemplo, al
ejecutar desde el código fuente), el mismo flujo ofrece la página de la release para instalar a mano.

Gmail funciona con una contraseña de aplicación y la verificación en dos pasos. Outlook.com y
Hotmail funcionan con el inicio de sesión de Microsoft (Microsoft Graph). Las cuentas de trabajo o
escuela de Microsoft 365 pueden funcionar si tu organización lo permite. Si no lo permite, la app
muestra un mensaje que puedes reenviar a tu administrador de TI. macOS y Linux quedan fuera del
alcance de 0.7.0.

## Por qué esta app

La CLI de CleanYourMail es el motor y la fuente de la verdad. Ya se encarga del acceso IMAP, la
clasificación, los planes, los movimientos reversibles y el diario de deshacer. Lo que no ofrece es
un camino corto para quien no quiere usar una terminal ni editar un archivo TOML.

Esta app añade ese camino sin duplicar el motor:

- Elige un proveedor y conéctate sin escribir una configuración a mano.
- Elige categorías y modo con casillas y botones de opción.
- Escanea, lee el informe e inspecciona el plan antes de que cambie nada.
- Aplica solo tras una revisión explícita y deshace desde la misma ventana.
- Lee todas las pantallas en inglés o español.

La app nunca implementa por su cuenta IMAP, la planificación, los movimientos, el deshacer ni la
cancelación de suscripciones. Llama al sidecar congelado de la CLI de CleanYourMail y muestra el
resultado, así que hay un solo modelo de seguridad y un solo conjunto de reglas.

## Capturas de pantalla

<p align="center">
  <img src="docs/images/app-provider.png" alt="Elige un proveedor e introduce la dirección del buzón" width="49%">
  <img src="docs/images/app-review.png" alt="Revisa el plan antes de aplicarlo" width="49%">
</p>

<p align="center"><em>Datos de demostración sintéticos. Elige un proveedor y revisa el plan antes de aplicar nada.</em></p>

## Requisitos

- Windows 10/11 x64 para el instalador.
- Python **3.12+** solo para ejecutar desde el código fuente.
- El sidecar de la CLI de CleanYourMail `2.0.1`. El instalador lo incluye; para desarrollo, apunta
  `CYM_CLI` a un `cym-cli.exe` compilado con el mismo contrato JSON. La app no ejecuta `mail.py`
  directamente.

## Desarrollo

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m cleanyourmail_app --version
```

`python -m cleanyourmail_app --version` imprime `CleanYourMail app 0.7.0`.

Ejecuta las pruebas:

```bash
python -m pytest -q
```

La suite usa fixtures de una CLI falsa. Nunca necesita un buzón real, credenciales ni acceso a la
red.

## Qué hace la app

1. **Bienvenida / proveedor.** Gmail, Outlook / Microsoft 365, Yahoo, iCloud, Fastmail, Proton
   Bridge o IMAP personalizado, y tu dirección de correo.
2. **Conexión.** Un flujo guiado con contraseña de aplicación para Gmail, el inicio de sesión de
   Microsoft (Graph) para Outlook.com, Hotmail y Microsoft 365, y ayuda con la contraseña de
   aplicación de cada proveedor para el resto. Nunca se pide la contraseña normal.
3. **Preferencias.** Categorías a limpiar, carpetas o archivo, protecciones, límites e idioma. Los
   límites por defecto siguen la CLI 2.0: 500 movimientos y 200 por grupo. Los nombres de las
   carpetas siguen el idioma de la app.
4. **Revisar y limpiar, por lotes.** Cada lote son los 5 remitentes más grandes. Una tabla por
   remitente muestra qué se mueve, qué se queda y por qué. Tras una confirmación se aplica el lote
   entero. El análisis cubre toda la bandeja de entrada.
5. **Comprobar.** Mira tus carpetas y después continúa o deshaz ese lote. **Continuar con el
   siguiente lote** repite los pasos 4 y 5 hasta que no quede nada.
6. **Darse de baja.** Se ofrece tras cada lote comprobado. Primero va una simulación, que avisa de
   que una baja no se puede deshacer. Enviar es opcional y se confirma antes; **No, gracias** lo
   omite. Los enlaces manuales solo se muestran como texto. En Outlook (Graph) la baja por correo
   está desactivada.
7. **Terminar.** Reglas para el correo nuevo: una exportación XML de Gmail o un archivo Sieve
   (Fastmail, Proton, personalizado); Outlook, Yahoo e iCloud reciben pasos manuales. El cierre
   muestra una línea de deshacer por lote y te recuerda quitar la contraseña de aplicación o el
   acceso de Microsoft.

Al abrir la app de nuevo, retoma el paso correcto a partir de `status --json` de la CLI. Los errores
de la CLI se muestran como mensajes claros en español o inglés. En Microsoft 365, un bloqueo de
consentimiento muestra un mensaje para reenviar a TI, con el ID de la app.

## Feedback

El feedback es **opcional y manual**. Ábrelo con el botón **Feedback** de la cabecera de la app o usa
el [formulario de la web](https://cleanyourmail.org/#feedback). No se recoge ningún dato de feedback
en segundo plano y el formulario no envía nada hasta que pulsas **Enviar** y aceptas la línea de
consentimiento. La única petición de red automática es la comprobación de actualizaciones descrita
arriba.

- La app rellena un **checklist editable** con las versiones de la app y del sidecar, la versión de
  Windows, el nombre del proveedor, el modo carpeta/archivado, las categorías seleccionadas y el
  idioma.
- Edita o borra todo lo que no quieras compartir. **No** incluyas contraseñas, tokens, direcciones
  de correo, asuntos, IDs de mensaje ni rutas de archivo en el mensaje ni en el checklist.
- El campo de contacto opcional es el único sitio para dejar un usuario de Discord, un nombre de
  usuario de GitHub o una dirección de correo. Nunca es obligatorio.
- La petición va a un Worker de Cloudflare (`cleanyourmail-feedback`), que la valida y la reenvía a
  un canal privado de Discord. El webhook de Discord es un secreto de Cloudflare y nunca se
  distribuye con la app ni con la web.
- **No hay cuenta, ni telemetría, ni analíticas, ni informes de fallos.** El Worker no almacena el
  cuerpo del mensaje y aplica un límite de frecuencia a corto plazo basado en la IP con sal.

<a id="provider-status"></a>

## Estado de los proveedores

| Proveedor | Ruta en la app | Estado |
|---|---|---|
| Gmail | Contraseña de aplicación + 2FA | correcto, validado con la CLI 2.0.1 |
| Outlook.com / Hotmail | Inicio de sesión de Microsoft (Graph) | funciona; la baja por correo está desactivada |
| Microsoft 365 | Inicio de sesión de Microsoft (Graph) | condicional: puede funcionar si tu organización lo permite; no validado en vivo |
| Yahoo, iCloud | Contraseña de aplicación | documentado, no validado en vivo |
| Fastmail | Contraseña de aplicación | documentado, sin smoke test |
| Proton Bridge | Contraseña de Bridge | documentado, sin smoke test |
| IMAP personalizado | Servidor; puerto fijo 993 con TLS | documentado, sin smoke test |

La app informa de estos estados con honestidad. No afirma que Microsoft 365, Yahoo o iCloud estén
validados.

## Modelo de seguridad

- **Local por defecto, salvo el feedback opcional.** Sin cuenta, nube ni telemetría, y sin acceso al
  cuerpo de los mensajes. La app hace dos peticiones propias: la consulta pública de releases de
  GitHub (solo versión e IP; como máximo cada seis horas o al pulsar **Actualizaciones**) y el POST
  de feedback tras pulsar Enviar y aceptar el consentimiento. El acceso de red al correo pertenece al
  sidecar.
- **Actualizaciones verificadas.** El instalador se descarga por HTTPS desde la release de GitHub, se
  comprueba con el SHA-256 publicado y solo se ejecuta tras una confirmación. El instalador 0.7.0 no
  tiene firma de código, así que SmartScreen puede avisar; el SHA-256 demuestra integridad, no autoría.
- **Solo la CLI.** La app no puede añadir capacidades que la CLI no tenga.
- **Ningún secreto en argv.** Las contraseñas de aplicación se escriben en el `password_file` de la
  CLI; la app nunca las pasa como argumentos de línea de comandos.
- **Ningún secreto en reposo en los ajustes de la app.** Los secretos nunca entran en QSettings, los
  registros, los diálogos de error ni la salida de las pruebas.
- **Revisar primero.** Ninguna escritura sin un plan revisado; deshacer queda a un clic.
- **Sin borrado permanente.** Los movimientos y el archivado son reversibles.
- **La baja es opcional y se confirma.** Tras un lote comprobado, la app hace primero una simulación
  y avisa de que no se puede deshacer. No se envía nada hasta que confirmes, y **No, gracias** la
  omite.
- **Inglés y español de primera clase.** Cada cadena vive en `i18n/*.json`.

Consulta [SECURITY.md](SECURITY.md) para saber cómo informar de una vulnerabilidad.

## Estructura del proyecto

| Ruta | Qué es |
|---|---|
| `src/cleanyourmail_app/` | Paquete de la app nativa. |
| `src/cleanyourmail_app/version.py` | Única fuente de la versión de la app. |
| `src/cleanyourmail_app/__main__.py` | Punto de entrada de `python -m cleanyourmail_app`. |
| `src/cleanyourmail_app/app.py` | Construye los servicios locales y abre el asistente. |
| `src/cleanyourmail_app/ui/` | Ventana, páginas, widgets, tema y recursos de PySide6. |
| `src/cleanyourmail_app/domain/` | Catálogo de proveedores, ajustes, preferencias y modelos de plan. |
| `src/cleanyourmail_app/services/` | Cliente del sidecar (`cli.py`), configuración (`config.py`), secretos (`secrets.py`), OAuth (`oauth.py`) y ajustes (`settings.py`). |
| `src/cleanyourmail_app/i18n/` | Cadenas en inglés y español. |
| `scripts/` | Compilaciones del sidecar y de la app, y el smoke test del instalador. |
| `packaging/` | Script de Inno Setup e iconos. |
| `tests/` | Suite de pytest y pytest-qt con fixtures de CLI falsa. |
| `docs/superpowers/specs/` | Documentos de diseño (app 0.3.0, feedback 0.4.0). |
| `docs/superpowers/plans/` | Plan de implementación tarea a tarea. |

## Enlaces

- Versiones publicadas de la app: <https://github.com/jparedesDS/cleanyourmail-app/releases/latest>
- Skill y CLI: <https://github.com/jparedesDS/cleanyourmail>
- Web: <https://cleanyourmail.org/>
- Modelo de seguridad: <https://github.com/jparedesDS/cleanyourmail/blob/master/docs/SAFETY.md>

## ❤️ Apoya el proyecto

Si este proyecto te resulta útil, puedes apoyar mi trabajo en Ko-fi o Buy Me a Coffee ☕

<a href="https://ko-fi.com/jparedesds" target="_blank"><img src="https://storage.ko-fi.com/cdn/kofi2.png?v=6" alt="Support me on Ko-fi" width="222"/></a> <a href="https://buymeacoffee.com/jparedesds" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="200"/></a>

## Licencia

MIT. Ver [LICENSE](LICENSE).

---

<div align="center">
  <sub>Creado y mantenido por <a href="https://jparedesds.com/">jparedesDS.com</a> · <a href="https://huggingface.co/jparedesDS">Hugging Face</a> · <a href="https://github.com/jparedesDS">GitHub</a></sub>
</div>
