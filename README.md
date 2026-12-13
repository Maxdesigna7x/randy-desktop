# Randy Desktop

Escritorio para **Arch Linux x86_64 con GNOME 51**. Incluye el tema Gris Neutro, iconos Papirus Dark, panel centrado, menú de inicio, animaciones, fondo 4K y una barra lateral de recursos.

## Vista previa

![Escritorio con ArcMenu abierto, barra de tareas centrada y monitor de recursos a la derecha](previews/escritorio.png)

La captura muestra el escritorio de Randy. El instalador configura favoritos de GNOME y deja fuera las aplicaciones personales.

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

Revisa la transacción de pacman y reinicia al terminar. Si ya usabas otro gestor de acceso, selecciona GNOME al entrar. El instalador conserva ese gestor. Los atajos Super+E y Ctrl+Alt+T abren Archivos y Ptyxis.

## Opciones

| Comando | Resultado |
| --- | --- |
| `./install.sh --dry-run` | Consulta paquetes locales y la versión disponible de GNOME sin hacer cambios. |
| `./install.sh` | Instala el escritorio, configura el arranque gráfico y aplica el perfil a tu cuenta. |
| `./install.sh --login --cpu` | Añade el estilo de GDM para todo el equipo y el control opcional de frecuencia de CPU. Puedes elegir cada opción por separado. |
| `USE_SU=1 ./install.sh` | Solicita la contraseña de root si tu usuario no tiene acceso a sudo. |

Si falta algún paquete, pacman ejecuta una actualización completa con `-Syu --needed`. Si ya están todos, se omite esa transacción. La lista está en [packages.txt](packages.txt). El instalador habilita GDM si no detecta otro gestor y NetworkManager si no detecta los servicios de red alternativos contemplados en el script. No particiona discos, crea cuentas ni instala controladores específicos de GPU.

El perfil se aplica solo con GNOME 51. Si una actualización instala otra versión, los paquetes quedan instalados y el script se detiene antes de aplicar las extensiones. Revisa la compatibilidad al actualizar GNOME. Una actualización desde la app Extensiones podría reemplazar los cambios locales de ArcMenu y Dash to Panel. Para recuperar las versiones incluidas, vuelve a ejecutar el instalador.

## Respaldo y restauración

Antes de reemplazar las ocho carpetas de extensiones, los archivos del tema y las claves seleccionadas de dconf, se guarda una copia privada en `~/.local/state/randy-desktop/backup-*`. Cada ejecución crea su propia copia. Para volver al estado inicial, usa la primera. Desde una terminal de tu sesión GNOME ejecuta lo siguiente con la ruta que imprimió el instalador.

```bash
python -I desktop.py --restore "$HOME/.local/state/randy-desktop/backup-XXXXXXXX"
```

Reinicia la sesión. La restauración reemplaza los archivos y preferencias gestionados, incluidos los cambios posteriores. Usa la misma versión del repositorio. Los paquetes, servicios y cambios opcionales del sistema se conservan. Los archivos globales distintos que se reemplazan con las opciones de sistema se respaldan junto al original con sufijo `.bak-<fecha Unix>`.

## Contenido y alcance

- [settings.json](settings.json) contiene las preferencias seleccionadas. Se generan las rutas del fondo y el botón de inicio para cada usuario. El panel usa el índice de pantalla 0 para que Dash to Panel detecte el monitor del equipo.
- Se usan favoritos de GNOME en lugar de accesos personales de Chrome y programas de trabajo. No se incluyen sesiones, documentos, credenciales, datos de red ni perfiles de monitor.
- Resource Sidebar e Icon Motion son las extensiones locales. La telemetría depende del hardware. Con `--cpu` se instala un auxiliar en /usr/local/libexec y una política de polkit que exige autenticación administrativa. Instalarlo no cambia las frecuencias. El control necesita CPUFreq.
- Se conserva el código de [ArcMenu](https://gitlab.com/arcmenu/ArcMenu) 74 y [Dash to Panel](https://github.com/home-sweet-gnome/dash-to-panel) 74 con adaptaciones locales del menú, búsqueda y favoritos compactos. También se incluyen [Vitals](https://github.com/corecoding/Vitals) 86, [AppIndicator](https://github.com/ubuntu/gnome-shell-extension-appindicator) 66, [DING](https://gitlab.com/rastersoft/desktop-icons-ng) 105 y [User Themes](https://gitlab.gnome.org/GNOME/gnome-shell-extensions) 78. Los metadatos y avisos originales se conservan en cada carpeta.
- Los componentes de terceros conservan sus propias licencias. Antes de redistribuir los fondos y el símbolo del menú, verifica los permisos de sus autores.

## Verificación

Con las dependencias instaladas, `bash tests/profile.sh` usa un HOME temporal y un bus D-Bus aislado. Compila los esquemas, aplica dos veces el perfil, compara los ajustes y comprueba la restauración. No instala paquetes ni prueba una sesión gráfica real.
