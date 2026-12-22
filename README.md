# Randy Desktop

Escritorio para **Arch Linux x86_64 con GNOME 51**. Incluye el tema Gris Neutro, iconos Papirus Dark, panel centrado, menú de inicio, animaciones, fondo 4K y una barra lateral de recursos.

**Actualización del 22 de diciembre de 2026** · GNOME Shell 51.2 en Wayland · 9 extensiones · [47 entradas de Inicio](APLICACIONES.md) · [Personalización y atajos](PERSONALIZACION.md)

## Vista previa

![ArcMenu con dos filas de favoritos, panel centrado y monitor de recursos con frecuencia de CPU](previews/escritorio.png)

La captura muestra el perfil personal en una sesión de prueba con los lanzadores del equipo. Incluye los 12 favoritos de Inicio y los 10 accesos del panel desplegado. La barra lateral usa Randy Monitor en Rust. El menú contextual incorpora [Desinstalar desde Inicio](PERSONALIZACION.md#desinstalar-desde-inicio).

### Inicio de sesión

![Pantalla de inicio de sesión de GDM con el tema Gris Neutro](previews/inicio-de-sesion.png)

Para aplicar este tema a GDM, ejecuta `./install.sh --login`. Cada cuenta conserva su nombre y su avatar.

## Instalar desde Arch mínimo

Parte de un Arch ya instalado y arrancado con conexión a Internet, controladores gráficos compatibles y una cuenta normal. Entra con esa cuenta, incluso si solo tienes una consola TTY. Necesitas permisos de sudo o conocer la contraseña de root.

Puedes descargar el proyecto sin cuenta de GitHub, GitHub CLI ni token. Desde tu cuenta normal, ejecuta lo siguiente.

```bash
sudo pacman -Syu --needed git
git clone https://github.com/Maxdesigna7x/randy-desktop.git
cd randy-desktop
./install.sh
```

Si no tienes sudo, sustituye el primer comando por `su -c 'pacman -Syu --needed git'`. Si prefieres revisar los paquetes antes de instalar, ejecuta `./install.sh --dry-run` desde la carpeta del proyecto.

También puedes [descargar el archivo comprimido](https://github.com/Maxdesigna7x/randy-desktop/archive/refs/heads/main.tar.gz) sin instalar Git. Desde la carpeta de descarga ejecuta `tar -xzf randy-desktop-main.tar.gz`, entra en `randy-desktop-main` y ejecuta `./install.sh`.

Revisa la transacción de pacman y reinicia al terminar. Si ya usabas otro gestor de acceso, selecciona GNOME al entrar. El instalador conserva ese gestor. El perfil base deja accesos de GNOME preparados para una instalación limpia.

## Reproducir el escritorio de Randy

Consulta [las aplicaciones del menú y su origen](APLICACIONES.md). Instala por separado los programas y las aplicaciones web que necesites. Si ya usas el escritorio de Randy, puedes pasar directamente a los siguientes comandos desde el repositorio actualizado. Cierra OpenXplorer antes de aplicar el perfil.

```bash
./install.sh --dry-run --personal --login --cpu
./install.sh --personal --login --cpu
```

Usa solo `--personal` para aplicar los favoritos, iconos, atajos y asociaciones de archivos sin los cambios opcionales de GDM y CPU. El perfil usa los programas disponibles en tu cuenta. Las aplicaciones externas, los perfiles y las sesiones se gestionan por separado. Consulta [qué modifica cada opción](PERSONALIZACION.md) antes de instalar.

## Opciones

| Comando | Resultado |
| --- | --- |
| `./install.sh --dry-run` | Consulta paquetes locales y la versión disponible de GNOME sin hacer cambios. |
| `./install.sh` | Instala el escritorio, configura el arranque gráfico y aplica el perfil a tu cuenta. |
| `./install.sh --personal` | Aplica el perfil personal a los lanzadores disponibles, incluidos Terminal, Lights, OpenXplorer y MD. |
| `python -I menu.py` | Consulta el menú y los anclados de la sesión GNOME en formato JSON. Solo lectura. |
| `./install.sh --login --cpu` | Añade el estilo de GDM para todo el equipo y el control opcional de frecuencia de CPU. Puedes elegir cada opción por separado. |
| `USE_SU=1 ./install.sh` | Solicita la contraseña de root si tu usuario no tiene acceso a sudo. |

Si falta algún paquete, pacman ejecuta una actualización completa con `-Syu --needed`. Si ya están todos, se omite esa transacción. Las dependencias base están en [packages.txt](packages.txt). Si faltan Cargo o rustc, se añade el paquete `rust`. La primera compilación de Randy Monitor puede descargar las dependencias declaradas en [Cargo.lock](monitor/Cargo.lock). El instalador habilita GDM si no detecta otro gestor y NetworkManager si no detecta los servicios de red alternativos contemplados en el script. No particiona discos, crea cuentas ni instala controladores específicos de GPU.

El perfil se aplica solo con GNOME 51. Si una actualización instala otra versión, los paquetes quedan instalados y el script se detiene antes de aplicar las extensiones. Revisa la compatibilidad al actualizar GNOME. Una actualización desde la app Extensiones podría reemplazar los cambios locales de ArcMenu y Dash to Panel. Para recuperar las versiones incluidas, vuelve a ejecutar el instalador.

## Respaldo y restauración

Antes de reemplazar las nueve carpetas de extensiones, los archivos del tema, las preferencias personales seleccionadas y las claves gestionadas de dconf, se guarda una copia privada en `~/.local/state/randy-desktop/backup-*`. Cada ejecución crea su propia copia. Para volver al estado inicial, usa la primera. Desde una terminal de tu sesión GNOME ejecuta lo siguiente con la ruta que imprimió el instalador.

```bash
python -I desktop.py --restore "$HOME/.local/state/randy-desktop/backup-XXXXXXXX"
```

Reinicia la sesión. La restauración reemplaza los archivos y preferencias gestionados, incluidos los cambios posteriores. Con `--personal` puede restaurar también los archivos completos de asociaciones y de configuración de OpenXplorer. Cierra esa aplicación antes de restaurar y mantén privados los respaldos. Usa la misma versión del repositorio. Los paquetes, servicios y cambios opcionales del sistema se conservan. Los archivos globales distintos que se reemplazan con las opciones de sistema se respaldan junto al original con sufijo `.bak-<fecha Unix>`.

## Contenido y alcance

- [settings.json](settings.json) contiene las preferencias seleccionadas. Se generan las rutas del fondo y el botón de inicio para cada usuario. El panel usa el índice de pantalla 0 para que Dash to Panel detecte el monitor del equipo.
- [personal/menu.json](personal/menu.json) guarda el orden exacto de los accesos. [personal/arch.txt](personal/arch.txt) enumera los paquetes oficiales que aportan lanzadores. El repositorio excluye credenciales, documentos, historial de uso, datos de red y perfiles de monitor.
- Las tres extensiones locales son Resource Sidebar, Icon Motion y Desinstalar desde Inicio. Los sensores dependen del hardware. La opción `--cpu` instala un auxiliar y una política de polkit. Las frecuencias solo cambian al aplicar un límite desde el monitor.
- El [organizador de Descargas](extras/descargas) es opcional y se activa por separado.
- Se conserva el código de [ArcMenu](https://gitlab.com/arcmenu/ArcMenu) 74 y [Dash to Panel](https://github.com/home-sweet-gnome/dash-to-panel) 74 con adaptaciones locales del menú, búsqueda y favoritos compactos. También se incluyen [Vitals](https://github.com/corecoding/Vitals) 86, [AppIndicator](https://github.com/ubuntu/gnome-shell-extension-appindicator) 66, [DING](https://gitlab.com/rastersoft/desktop-icons-ng) 105 y [User Themes](https://gitlab.gnome.org/GNOME/gnome-shell-extensions) 78. Los metadatos y avisos originales se conservan en cada carpeta.
- Los componentes de terceros conservan sus propias licencias. Antes de redistribuir los fondos y los iconos, verifica los permisos de sus autores.

## Verificación

Con las dependencias instaladas, `bash tests/profile.sh` usa una carpeta personal temporal y un bus D-Bus aislado. Ejecuta las pruebas de Rust, lee dos muestras, compila los esquemas y aplica dos veces cada perfil. Comprueba la restauración, el tratamiento de accesos ausentes y la conservación de preferencias ajenas. No instala paquetes ni modifica GDM.

Para comprobar esta versión también se inició GNOME Shell 51.2 en una sesión Wayland aislada. Se verificaron las nueve extensiones, los nombres y el orden de las 47 entradas, los favoritos, la barra de recursos y la opción de desinstalación. Las capturas del escritorio y del menú contextual proceden de esa sesión.
