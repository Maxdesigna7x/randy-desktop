# Perfil personal de Randy

Configuración observada el 22 de diciembre de 2026 en Arch Linux con GNOME Shell 51.2, Wayland y español de México. La [lista de aplicaciones](APLICACIONES.md) incluye los nombres visibles y enlaces a los proyectos.

## Qué cambia en el escritorio

| Zona | Aspecto y comportamiento |
| --- | --- |
| GNOME Shell y GTK 4 | Gris Neutro oscuro, acento azul, ventanas `#222222`, vistas `#1d1d1d` y cabeceras `#292929`. Botones de minimizar, maximizar y cerrar a la derecha. |
| Fondo y escritorio | Fondo geométrico 4K con ajuste de zoom, también en el bloqueo. DING oculta los iconos de la carpeta personal y los volúmenes. La papelera queda visible. |
| Inicio | ArcMenu con diseño 11 centrado abajo, símbolo blanco de 28 px, esquinas de 14 px e iconos de 48 px. El buscador, los favoritos y la cuadrícula completa comparten la vista. El pie incluye la cuenta y el apagado. |
| Barra de tareas | Dash to Panel de 48 px, fondo `#1e1e1e` al 83 % e indicadores blancos. Las aplicaciones abiertas permanecen visibles y los favoritos aparecen al pasar por un espacio libre. El reloj muestra día de la semana y formato de 12 horas. |
| Animaciones | Icon Motion desplaza suavemente los iconos al pasar el cursor y responde al abrir Inicio, activar aplicaciones y minimizar ventanas. |
| Sensores | Vitals muestra las temperaturas de CPU y GPU a la izquierda, si hay sensores disponibles. Resource Sidebar reúne las gráficas y el uso de CPU, RAM, disco, red y GPU a la derecha. |
| Inicio de sesión | La opción `--login` aplica el fondo de GDM, el cuadro de contraseña redondeado y el acento gris. Oculta el logo inferior con un ajuste de dconf cuando reconoce el perfil de GDM. |

Los ajustes de [settings.json](settings.json) y los archivos de [Gris Neutro](files/.local/share/themes/Gris-Neutro) se aplican también con el perfil base. El instalador adapta las rutas a la cuenta y usa el índice de pantalla 0 para que Dash to Panel identifique el monitor.

## Qué añade `--personal`

Instala primero las aplicaciones que quieras conservar, cierra OpenXplorer y ejecuta `./install.sh --personal`. La opción reemplaza las listas de favoritos, combina las preferencias indicadas abajo y crea un respaldo privado. Puedes volver a ejecutarla después de añadir aplicaciones.

- **Inicio y panel.** Restaura los [12 favoritos y los 10 anclados](personal/menu.json) en el orden del equipo. Omite los lanzadores ausentes u ocultos. Si solo encuentra Configuración en Inicio o el panel queda vacío, usa los accesos base en esa zona y da preferencia a Terminal, MD y Veloz si están disponibles.
- **Iconos.** Aplica [cinco iconos](personal/icons) a ChatGPT, WhatsApp Web, PhotoCraft, XDM y Antigravity 2 mediante copias locales de los lanzadores. El nombre visible de PhotoCraft es Photoshop. Para el lanzador estándar de PhotoCraft usa XWayland. Los demás iconos proceden de Papirus Dark o de cada aplicación.
- **OpenXplorer.** Abre carpetas y rutas SMB. La [configuración visual](personal/openxplorer.json) usa vista de detalles, texto al 110 %, menú contextual estilo Windows 11, selección azul y esquinas de 15 px. Muestra extensiones de archivos, abre en «Este equipo» y desactiva las animaciones de zoom y redimensionado. Combina estas preferencias con la configuración de versión 2. Los lanzadores estándar usan el renderizador Cairo.
- **Asociaciones.** Chrome abre HTML y enlaces HTTP y HTTPS. MD abre Markdown y texto plano. WordCraft abre DOCX. ChatGPT y Antigravity atienden sus enlaces de aplicación. Cada cambio depende de que exista su lanzador.
- **Aplicaciones base.** Cuando detecta los binarios y lanzadores locales de Terminal, MD y Veloz, omite la instalación de Ptyxis, Editor de texto y Calculadora de GNOME, respectivamente. Conserva los paquetes ya instalados.

### Iconos de los lanzadores

| ChatGPT | WhatsApp Web | Photoshop | XDM | Antigravity 2 |
| :---: | :---: | :---: | :---: | :---: |
| <img alt="ChatGPT oscuro" src="personal/icons/chatgpt.png" width="64"> | <img alt="WhatsApp oscuro" src="personal/icons/whatsapp.png" width="64"> | <img alt="PhotoCraft con las letras Ps" src="personal/icons/photocraft.png" width="64"> | <img alt="Nube de descarga de XDM" src="personal/icons/xdm.png" width="64"> | <img alt="Segundo perfil de Antigravity" src="personal/icons/antigravity-2.png" width="64"> |

## Atajos y monitor lateral

| Acción | Resultado |
| --- | --- |
| Super izquierdo | Abre Inicio. |
| Super + E | Abre la carpeta personal con el gestor de archivos predeterminado. |
| Ctrl + Alt + T | Abre Terminal si el perfil personal encuentra `~/.local/bin/term` y su lanzador. En los demás casos abre Ptyxis. |
| Ctrl + Alt + L | Alterna las luces de la RAM si el perfil personal encuentra Lights y `~/.local/share/focotron/focotron`. |
| Ctrl + Espacio o Super + Espacio | Cambia de fuente de entrada. En el equipo de referencia se usan los teclados estadounidense y latinoamericano. |
| Shift + Alt izquierdo | Muestra u oculta el monitor lateral. También aparece al pasar el puntero por la zona libre del borde superior derecho. |
| Clic en el monitor o en la chincheta | El cuerpo alterna entre compacto y expandido. La chincheta controla el anclaje de forma independiente. |

El monitor empieza sin fijar y recuerda el tamaño expandido. La fila de CPU muestra porcentaje, GHz y temperatura si hay lecturas disponibles. Con `--cpu` el botón de límite de frecuencia aparece junto al título. El auxiliar usa CPUFreq y requiere autenticación administrativa para aplicar cambios.

Se incluye el [código Rust](monitor) de [Randy Monitor 1.0](https://github.com/Maxdesigna7x/resource-sidebar/tree/a12453ddaa76bcf5fe706f02c68e7234176ca57d). El instalador lo compila con las versiones de `Cargo.lock`. La barra escribe las últimas 60 muestras en `$XDG_RUNTIME_DIR/randy-monitor-v1.json` con permisos 0600 para que los monitores compatibles puedan precargar sus gráficas. Ese historial se queda en la sesión local.

## Desinstalar desde Inicio

Haz clic derecho en un lanzador y elige **Desinstalar…**. La extensión solicita confirmación. Para paquetes de Arch comprueba el propietario y la operación prevista con pacman, excluye componentes protegidos y solicita autorización con polkit. En instalaciones locales reconocidas propone mover archivos a la papelera. Si solo reconoce el acceso, ofrece retirarlo. Para aplicaciones de Chrome o Wine abre su gestor cuando está disponible.

![Menú contextual de XDM con la opción Desinstalar](previews/desinstalar.png)

## Extras del equipo

Estos ajustes quedan separados del instalador para que cada equipo elija qué servicios iniciar y qué carpetas gestionar.

- **OpenXplorer.** Desde sus preferencias de aplicaciones predeterminadas se activa la integración de «Mostrar en carpeta» y de los diálogos Abrir y Guardar. En el equipo se usa el portal `io.winspace.Development` y `GTK_USE_PORTAL=1` para GTK 3.
- **Inicio automático.** Lights restaura la iluminación, XDM arranca minimizado y Relojes se ejecuta como servicio. ArtCraft tiene un temporizador diario de actualización. Las unidades de montaje diferido de discos dependen del hardware local.
- **Perfiles.** Los lanzadores Antigravity 2 y Codex — Cuenta 2 usan directorios de datos independientes. Para reproducirlos se necesitan perfiles propios. El instalador conserva los accesos existentes y no crea sesiones de usuario.
- **Descargas.** El [organizador opcional](extras/descargas) clasifica archivos y carpetas de `~/Descargas` un minuto después de iniciar el gestor de usuario y cada hora. Evita enlaces simbólicos, descargas parciales y sobrescrituras. **Mueve archivos y carpetas**, así que revisa el script y sus categorías antes de activarlo.
