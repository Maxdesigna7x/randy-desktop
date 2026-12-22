# Randy Desktop

Escritorio para **Arch Linux x86_64 con GNOME 51**. Incluye el tema Gris Neutro, iconos Papirus Dark, panel centrado, menú de inicio, animaciones, fondo 4K y una barra lateral de recursos.

**Actualización del 22 de diciembre de 2026** · GNOME Shell 51.2 en Wayland · 9 extensiones · [47 entradas de Inicio](APLICACIONES.md) · [Personalización y atajos](PERSONALIZACION.md)

**Guía de instalación** · [Desde cero o junto a otro sistema](#instalación-desde-cero-para-agentes) · [Arch ya instalado](#instalar-desde-arch-mínimo) · [Recuperación](#recuperación-sin-formatear)

## Vista previa

![ArcMenu con dos filas de favoritos, panel centrado y monitor de recursos con frecuencia de CPU](previews/escritorio.png)

La captura muestra el perfil personal en una sesión de prueba con los lanzadores del equipo. Incluye los 12 favoritos de Inicio y los 10 accesos del panel desplegado. La barra lateral usa Randy Monitor en Rust. El menú contextual incorpora [Desinstalar desde Inicio](PERSONALIZACION.md#desinstalar-desde-inicio).

### Inicio de sesión

![Pantalla de inicio de sesión de GDM con el tema Gris Neutro](previews/inicio-de-sesion.png)

Para aplicar este tema a GDM, ejecuta `./install.sh --login`. Cada cuenta conserva su nombre y su avatar.

## Instalación desde cero para agentes

Randy Desktop es un perfil de **Arch Linux x86_64 con GNOME 51**. La ISO oficial instala la base. El script `install.sh` prepara el escritorio desde una cuenta normal de Arch. Lee la guía completa antes de escribir en el disco. Ejecuta cada bloque por separado y verifica su resultado antes de continuar.

| Situación inicial | Ruta |
| --- | --- |
| Windows u otra distribución Linux que se conservará | Prepara espacio sin asignar y el USB en el paso 1. Arranca la ISO en modo UEFI. |
| Otro Linux con herramientas de Arch y una partición de destino independiente | Puedes usar la ruta sin USB del paso 1 si cumples sus condiciones. |
| Disco nuevo o vacío | Arranca la ISO. En el paso 3 crea GPT, una partición EFI y una raíz. |
| Ya estás dentro del Arch que quieres personalizar | Salta a [Instalar desde Arch mínimo](#instalar-desde-arch-mínimo). No particiones ni reinstales el cargador. |

**Alcance de esta receta.** PC x86_64, UEFI de 64 bits, GPT, GRUB, raíz ext4 nueva sin cifrar y partición de sistema EFI (ESP) FAT32 montada en `/efi`. El kernel y el initramfs quedan en `/boot`, dentro de la raíz. Se usa el selector de arranque UEFI para elegir sistema. Si el destino requiere cifrado, RAID, LVM, BIOS heredado, MBR, arranque firmado o hibernación, define una ruta específica antes de particionar. No conviertas ni desactives esas funciones por tu cuenta.

### 1. Preparar el equipo desde el sistema actual

**Antes de modificar particiones**, comprueba que haya una copia recuperable de los datos importantes y un medio de recuperación. Registra fuera del disco de destino el mapa de particiones, el orden de arranque y una copia de la ESP si ya existe. No guardes contraseñas, claves de recuperación ni identificadores del equipo en el repositorio.

- **Windows.** Comprueba el modo UEFI en `msinfo32` y el cifrado con `manage-bde -status`. Si hay BitLocker o cifrado de dispositivo, el propietario debe tener la clave de recuperación disponible fuera del PC. Sigue las indicaciones de Microsoft para [suspender y reanudar la protección](https://learn.microsoft.com/troubleshoot/windows-client/windows-security/suspend-bitlocker-protection-non-microsoft-updates) antes de cambios de arranque que lo requieran. Desactiva Inicio rápido para el arranque dual y apaga completamente Windows. Para liberar espacio, antes de apagar abre `diskmgmt.msc`, [reduce el volumen NTFS](https://learn.microsoft.com/en-us/windows-server/storage/disk-management/shrink-a-basic-volume) y deja el resultado **sin asignar**. Conserva Windows, la ESP, MSR y recuperación.
- **Linux.** Inspecciona `lsblk -f`, `findmnt /` y `swapon --show`. Si necesitas reducir una partición, usa un medio externo con GParted y un sistema de archivos que permita reducción, desmontado y con respaldo. No reduzcas solo el límite de la partición. Si ya tienes espacio libre o un segundo disco vacío, omite la reducción.
- **USB desde cualquiera de los dos.** Descarga la [ISO x86_64 y su firma](https://archlinux.org/download/), compara el SHA-256 con el publicado y verifica la firma siguiendo las instrucciones de esa página. Usa Rufus en Windows o «Restaurar imagen de disco» de Discos en Linux. Verifica modelo y capacidad del USB antes de grabar, porque se borrará. Consulta la [guía de medios de Arch](https://wiki.archlinux.org/title/USB_flash_installation_medium). Arranca la entrada UEFI del USB. Si Secure Boot impide arrancar, detente y acuerda con el propietario cómo conservar su política de seguridad. Esta receta no firma GRUB.
- **Sin USB desde Linux.** Si el anfitrión ya es Arch y arranca en UEFI, instala `sudo pacman -Syu --needed arch-install-scripts archlinux-keyring gptfdisk dosfstools e2fsprogs efibootmgr`. Comprueba que el anfitrión usa repositorios oficiales de Arch y que no hay repositorios de terceros que sustituyan paquetes de la base. Usa `sudo -i`, la red del anfitrión y un destino distinto de su raíz, sus montajes y su swap. Tanto la raíz nueva como la ESP deben estar libres de montajes activos. Si la ESP está en uso, utiliza la ISO. Para otra distribución existe la [ruta oficial con bootstrap](https://wiki.archlinux.org/title/Install_Arch_Linux_from_existing_Linux). Si no dispones de un entorno Arch con llavero, mirrors y herramientas verificados, usa el USB.

**Continuidad del agente.** Antes de cada reinicio deja al usuario el enlace a esta guía, el paso pendiente, el perfil elegido y una nota local con los destinos aprobados. El agente puede perder acceso al reiniciar. Si ocurre, el usuario deberá seleccionar el medio o la entrada UEFI y retomar la guía desde el nuevo entorno. Vuelve a identificar los discos después de cada arranque.

### 2. Comprobar el entorno de instalación

En la ISO entra como root. Si necesitas Wi-Fi, ejecuta `iwctl`, identifica la interfaz con `device list` y usa `station INTERFAZ scan`, `station INTERFAZ get-networks` y `station INTERFAZ connect "RED"`. Escribe la contraseña en el diálogo local y sal con `exit`. En la ISO activa la sincronización con `timedatectl set-ntp true`. Desde otro Arch conserva su red y reloj.

Abre **Bash** con `bash` y mantén esa misma shell hasta el paso 5. Si falla una comprobación, detente. Los nombres de variables en mayúsculas representan valores de este equipo.

```bash
uname -m
cat /sys/firmware/efi/fw_platform_size
timedatectl status
curl -fsS https://archlinux.org/ -o /dev/null
lsblk -e7 -o NAME,PATH,MODEL,SIZE,TYPE,PTTYPE,PARTTYPE,FSTYPE,LABEL,PARTUUID,MOUNTPOINTS
findmnt /
findmnt -R /mnt
swapon --show
efibootmgr -v
lscpu
lspci -k | grep -A3 -E 'VGA|3D|Display'
```

Confirma `x86_64`, `64`, reloj correcto, HTTPS funcional, variables EFI accesibles y `/mnt` vacío y sin montajes. Es normal que `findmnt -R /mnt` no devuelva filas. Identifica el USB para excluirlo. En un equipo con otro sistema, anota el `BootOrder` completo y la entrada que lo inicia. Comprueba que no exista ya una entrada llamada `RandyArch`.

### 3. Elegir y preparar las particiones

Presenta al propietario una tabla con disco físico, modelo, capacidad, partición o intervalo libre, tamaño, sistema de archivos actual, uso previsto y acción exacta. **Confirma el destino antes de escribir** si no estaba autorizado inequívocamente. Una partición sin etiqueta o sin montar puede contener datos. Si no puedes identificarla, detente.

1. Inspecciona el disco mediante `fdisk -l`. Abre `cfdisk /dev/DISCO` sustituyendo el marcador por el disco completo verificado. Revisa todos los cambios antes de elegir **Write**. Sal con **Quit** si algo no coincide.
2. **Disco vacío**. Elige GPT solo en un disco nuevo sin tabla. Crea una ESP de 1 GiB de tipo `EFI System` y una raíz de tipo `Linux filesystem` en el espacio restante. Un segundo disco vacío con ESP propia permite arrancar sin depender del primero.
3. **Disco compartido**. Conserva la tabla GPT, reutiliza la ESP existente y crea únicamente la raíz en el espacio sin asignar. Como referencia, reserva 80 GiB o más para escritorio y aplicaciones si hay espacio. Si ya se reservó una partición vacía para Arch, omite `cfdisk`. No borres particiones para obtener espacio.
4. Repite `lsblk` y compara con el plan. Define los destinos por **PARTUUID**, no por el orden de detección. Reemplaza los dos marcadores antes de ejecutar.

```bash
ROOT=/dev/disk/by-partuuid/PARTUUID_DE_LA_RAIZ_NUEVA
ESP=/dev/disk/by-partuuid/PARTUUID_DE_LA_ESP
lsblk -o PATH,PKNAME,SIZE,TYPE,PARTTYPE,FSTYPE,PARTUUID,MOUNTPOINTS "$ROOT" "$ESP"
wipefs --no-act "$ROOT" "$ESP"
```

Los dos destinos deben ser particiones distintas, sin montar y sin uso como swap. La raíz debe estar vacía y ser la autorizada para formatear. Si hay firmas inesperadas, detente. La ESP debe ser de tipo EFI. Si se reutiliza, comprueba que es FAT32 y haz una copia de sus archivos en almacenamiento externo antes de escribir en ella. Para inspeccionarla puedes usar `mount --mkdir -o ro "$ESP" /run/esp-revision`. Verifica la copia y desmonta con `umount /run/esp-revision` antes de seguir.

**Solo para una ESP recién creada y vacía**, ejecuta `mkfs.fat -F 32 "$ESP"` tras confirmar su identidad. **Nunca formatees una ESP existente.** El siguiente bloque destruye el contenido de la raíz nueva seleccionada.

```bash
test "$(lsblk -dnro TYPE "$ROOT")" = part &&
test "$(lsblk -dnro PARTTYPE "$ROOT")" = 0fc63daf-8483-4772-8e79-3d69d8477de4 &&
test "$(lsblk -dnro PARTTYPE "$ESP")" = c12a7328-f81f-11d2-ba4b-00a0c93ec93b &&
MONTAJES=$(lsblk -dnro MOUNTPOINTS "$ROOT" "$ESP") &&
test -z "${MONTAJES//[[:space:]]/}" &&
test "$(lsblk -dnro TYPE "$ESP")" = part &&
test "$(readlink -f "$ROOT")" != "$(readlink -f "$ESP")" &&
test "$(blkid -s TYPE -o value "$ESP")" = vfat &&
FIRMAS=$(wipefs --no-act --noheadings -O TYPE "$ROOT") &&
test -z "$FIRMAS" &&
mkfs.ext4 -L RandyArch "$ROOT"
```

Las comprobaciones requieren los tipos GPT estándar de Linux filesystem y EFI System. Si no se completó el formateo, no continúes. Nunca repitas este bloque al reanudar una instalación.

```bash
mount "$ROOT" /mnt &&
mount --mkdir -o umask=0077 "$ESP" /mnt/efi
findmnt -R /mnt
df -h /mnt /mnt/efi
ls -la /mnt/efi
if test -d /mnt/efi/EFI; then ls -la /mnt/efi/EFI; fi
```

Verifica ambos orígenes, espacio suficiente y que `/mnt/efi/EFI/RandyArch` no exista. En una ESP nueva puede faltar el directorio `EFI`. En una compartida, verifica que sigan presentes los cargadores anteriores. Si hay un conflicto de nombre, detente y elige otro identificador en todos los pasos.

### 4. Instalar Arch y configurar el sistema nuevo

En la misma shell del instalador elige `intel-ucode` para Intel o `amd-ucode` para AMD según `lscpu`. En una máquina virtual consulta al hipervisor y quita el argumento `"$UCODE"` de pacstrap si procede. Verifica de nuevo que ambos montajes corresponden al plan. Consulta la [guía de Arch](https://wiki.archlinux.org/title/Installation_guide) y el [manual de pacstrap](https://man.archlinux.org/man/pacstrap.8).

```bash
UCODE=intel-ucode
mountpoint -q /mnt && mountpoint -q /mnt/efi &&
pacstrap -K /mnt base linux linux-firmware "$UCODE" grub efibootmgr \
  dosfstools e2fsprogs networkmanager sudo nano git pciutils
```

Genera una propuesta de `fstab`. Comprueba los UUID con `blkid "$ROOT" "$ESP"`. Deben figurar únicamente la raíz ext4 en `/` y la ESP en `/efi`. Si hay montajes del anfitrión, del USB o entradas duplicadas, corrige los montajes y repite la generación.

```bash
genfstab -U /mnt > /mnt/etc/fstab.propuesto
cat /mnt/etc/fstab.propuesto
blkid "$ROOT" "$ESP"
```

Solo en la instalación nueva, después de revisar el archivo, ejecuta lo siguiente. Si estás recuperando una instalación existente, conserva su `fstab`.

```bash
install -m 644 /mnt/etc/fstab.propuesto /mnt/etc/fstab &&
arch-chroot /mnt /bin/bash
```

**Dentro del chroot**, confirma que `cat /etc/os-release` identifica Arch y que `findmnt /efi` muestra la ESP elegida. Estos valores reproducen la zona horaria, idioma y teclado de consola del equipo de referencia. Adapta el usuario, el nombre del equipo y la región al propietario. Para teclado latinoamericano en consola puedes cambiar `es` por `la-latin1`.

```bash
USUARIO=randy
EQUIPO=randy-arch
ln -sf /usr/share/zoneinfo/America/Mexico_City /etc/localtime
sed -i -E 's/^#(es_MX.UTF-8 UTF-8|en_US.UTF-8 UTF-8)/\1/' /etc/locale.gen
locale-gen
printf 'LANG=es_MX.UTF-8\n' > /etc/locale.conf
printf 'KEYMAP=es\n' > /etc/vconsole.conf
printf '%s\n' "$EQUIPO" > /etc/hostname
useradd -m -G wheel -s /bin/bash "$USUARIO"
passwd "$USUARIO"
passwd
```

El propietario introduce las dos contraseñas localmente. El segundo `passwd` corresponde a root. No las pongas en comandos ni en informes. En un equipo con reloj de hardware en UTC ejecuta `hwclock --systohc --utc`. En arranque dual comprueba primero la convención del otro sistema y acuerda una común antes de cambiar el reloj físico.

```bash
printf '%%wheel ALL=(ALL:ALL) ALL\n' > /etc/sudoers.d/10-wheel
chmod 0440 /etc/sudoers.d/10-wheel
visudo -c
id "$USUARIO"
systemctl enable NetworkManager.service systemd-timesyncd.service
findmnt --verify --verbose
```

**Gráficos.** Para Intel o AMD instala `pacman -S --needed mesa`. Para una RTX 3060 como la del equipo de referencia, con el kernel `linux`, usa `pacman -S --needed linux-headers nvidia-open-dkms nvidia-utils` y comprueba con `dkms status` que el módulo está instalado para el kernel de destino. En otros modelos o kernels comprueba primero la [compatibilidad del controlador](https://wiki.archlinux.org/title/NVIDIA). No deduzcas el kernel de destino con `uname -r` dentro del chroot, porque muestra el del anfitrión.

### 5. Instalar GRUB y conservar el arranque anterior

Todavía en el chroot, comprueba que `/boot` pertenece a la raíz nueva y `/efi` es la ESP correcta. Usa un directorio propio de GRUB. [La opción `--no-nvram`](https://man.archlinux.org/man/grub-install.8) deja el registro de la entrada UEFI para el paso siguiente. Evita `--removable` y conserva `EFI/BOOT`, `EFI/Microsoft` y los demás cargadores existentes.

```bash
mkinitcpio -P &&
mountpoint -q /efi &&
test ! -e /efi/EFI/RandyArch &&
grub-install --target=x86_64-efi --efi-directory=/efi --bootloader-id=RandyArch --no-nvram &&
grub-mkconfig -o /boot/grub/grub.cfg &&
grub-script-check /boot/grub/grub.cfg
ls -lh /boot/vmlinuz-linux /boot/initramfs-linux.img /efi/EFI/RandyArch/grubx64.efi
grep -E 'menuentry |root=UUID=' /boot/grub/grub.cfg
```

Comprueba el resultado de cada comando, los tres archivos y la entrada de Arch con la raíz correcta. Si falla algo, no reinicies. Sal con `exit` **una sola vez** para volver a la shell de instalación, donde definiste `ROOT` y `ESP`.

```bash
DISCO_EFI="/dev/$(lsblk -dnro PKNAME "$ESP")"
NUM_EFI=$(lsblk -dnro PARTN "$ESP")
printf 'Disco de la ESP = %s, número de partición = %s\n' "$DISCO_EFI" "$NUM_EFI"
lsblk -o PATH,SIZE,FSTYPE,PARTUUID,MOUNTPOINTS "$DISCO_EFI"
efibootmgr -v
```

Valida que el número y disco corresponden a la **ESP**, incluso si la raíz está en otro disco. Si ya existe una entrada para ese archivo, reutilízala. Si no existe, créala una sola vez y comprueba su ruta y PARTUUID. En arranque dual usa `--create-only` para mantener el orden previo. En un equipo nuevo sin ningún otro sistema reemplaza `--create-only` por `--create` para que la entrada quede en el orden permanente.

```bash
efibootmgr --create-only --disk "$DISCO_EFI" --part "$NUM_EFI" \
  --label RandyArch --loader '\EFI\RandyArch\grubx64.efi'
efibootmgr -v
```

En arranque dual identifica los cuatro dígitos hexadecimales de la entrada nueva. Si ya hay un `BootNext` pendiente, consulta al propietario antes de reemplazarlo. Para probar Arch una sola vez usa `efibootmgr --bootnext XXXX` sustituyendo `XXXX` por esos cuatro dígitos. Comprueba con `efibootmgr -v` que `BootNext` apunta a RandyArch y que `BootOrder` sigue intacto. Consulta el [manual de efibootmgr](https://man.archlinux.org/man/efibootmgr.8.en).

```bash
sync
umount -R /mnt
```

Si el desmontaje falla, localiza el proceso que usa el destino y ciérralo normalmente. Con los datos guardados y autorización para reiniciar, ejecuta `reboot` y retira el USB cuando corresponda. En arranque dual, en la primera sesión de Arch y **antes de reiniciar otra vez**, añade RandyArch al final del orden persistente desde el firmware o con `sudo efibootmgr --bootorder LISTA`. Consulta primero `sudo efibootmgr -v` y verifica que el firmware conserva la entrada. Si ya figura en el orden, no la dupliques. Sustituye `LISTA` por todos los identificadores del orden original, en su orden, separados por comas, seguidos del nuevo identificador. Verifica el resultado. Cambia el sistema predeterminado solo si el propietario lo desea. El menú de firmware permite elegir Windows o el Linux anterior aunque no aparezcan en GRUB.

### 6. Instalar el escritorio y verificar la entrega

Inicia sesión con la cuenta normal en la consola del nuevo Arch. Comprueba `findmnt /`, `findmnt /efi`, `sudo -v`, `nmcli device status` y `timedatectl`. Para Wi-Fi usa `nmcli device wifi list` y `nmcli --ask device wifi connect "RED"`. Con la red activa, sigue [Instalar desde Arch mínimo](#instalar-desde-arch-mínimo). Antes de confirmar la instalación consulta `./install.sh --dry-run`. Si la versión ofrecida no es GNOME 51, revisa la compatibilidad del perfil antes de aplicarlo. Evita las actualizaciones parciales de Arch.

Para replicar el equipo de Randy sigue [Reproducir el escritorio de Randy](#reproducir-el-escritorio-de-randy) y la [lista de aplicaciones](APLICACIONES.md). Configura en GNOME los teclados estadounidense y latinoamericano si se desea ese orden. El propietario debe iniciar sesión en sus propias aplicaciones. Deja constancia de las que falten y de las opciones que aplicaste.

Tras reiniciar, abre una terminal **dentro de la sesión gráfica** en la carpeta del repositorio.

```bash
gnome-shell --version
echo "$XDG_SESSION_TYPE"
systemctl get-default
systemctl is-active display-manager NetworkManager
systemctl --failed
systemctl --user --failed
gnome-extensions list --enabled
gnome-extensions list --active
python -I menu.py
```

- Comprueba GNOME 51 en Wayland, inicio gráfico, red, sonido, resolución, aceleración gráfica y las nueve extensiones activas. Si usaste NVIDIA, comprueba también `nvidia-smi`.
- Prueba Inicio, Super + E, Ctrl + Alt + T y Shift + Alt izquierdo. Compara el menú con [la referencia](APLICACIONES.md) teniendo en cuenta las aplicaciones disponibles. Verifica el fondo, la barra inferior, los iconos y la lectura de sensores.
- En arranque dual inicia también el sistema anterior desde el selector UEFI. Reanuda BitLocker si se suspendió, confirma su estado y vuelve a comprobar que ambos sistemas arrancan. Conserva el medio de recuperación hasta terminar.
- Entrega un resumen con la versión instalada, particiones utilizadas, orden de arranque, ruta del respaldo del perfil y pruebas realizadas. Marca las verificaciones pendientes. Nunca declares probado un reinicio que no hayas observado.

### Recuperación sin formatear

Si falla el arranque, selecciona el cargador anterior en UEFI. Para reparar Arch arranca la ISO en modo UEFI, repite la identificación del paso 2 y vuelve a definir `ROOT` y `ESP` por sus PARTUUID. **Omite el particionado, los formatos y pacstrap.** Monta primero la raíz en `/mnt` y después la ESP en `/mnt/efi` como en el paso 3. Comprueba `/mnt/etc/fstab`, `efibootmgr -v` y los archivos de arranque. Entra con `arch-chroot /mnt /bin/bash`. Si solo falta la entrada UEFI, regístrala desde fuera del chroot sin reinstalar GRUB. Si falta el initramfs, corrige la causa y ejecuta `mkinitcpio -P`. Para reparar un GRUB existente respalda su carpeta, verifica que pertenece a este Arch y sigue la [guía de GRUB](https://wiki.archlinux.org/title/GRUB).

Si Arch llega a la consola pero falla GNOME, entra con Ctrl + Alt + F3 y revisa `journalctl -b -u gdm`, `journalctl -b -p err` y `systemctl --failed`. Revisa el controlador antes de modificar el cargador. Si el problema apareció al aplicar el perfil, usa [Respaldo y restauración](#respaldo-y-restauración). El respaldo del escritorio cubre los archivos y preferencias gestionados de la cuenta. Los datos del disco y las entradas UEFI requieren sus propias copias.

## Instalar desde Arch mínimo

Parte de un Arch ya instalado y arrancado con conexión a Internet, controladores gráficos compatibles y una cuenta normal. Entra con esa cuenta, incluso si solo tienes una consola TTY. Necesitas permisos de sudo o conocer la contraseña de root.

Puedes descargar el proyecto sin cuenta de GitHub, GitHub CLI ni token. Desde tu cuenta normal, ejecuta lo siguiente.

```bash
sudo pacman -Syu --needed git
git clone https://github.com/Maxdesigna7x/randy-desktop.git
cd randy-desktop
./install.sh --dry-run
```

Revisa la versión de GNOME y las dependencias. Si se ofrece GNOME 51, ejecuta `./install.sh` para el perfil base o elige [las opciones personales](#reproducir-el-escritorio-de-randy). Si no tienes sudo, sustituye el primer comando por `su -c 'pacman -Syu --needed git'`.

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
