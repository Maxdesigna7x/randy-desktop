# Organizador opcional de Descargas

El temporizador ejecuta [organizador.sh](organizador.sh) un minuto después del inicio del gestor de usuario y cada hora. La carpeta de origen es `~/Descargas`. El script mueve también los directorios completos a `carpetas`. Si un destino ya existe, añade un número al nombre. Las extensiones de descarga parcial que reconoce se quedan en su sitio.

Para probarlo con archivos de ejemplo desde la raíz del repositorio, usa un directorio aislado.

```bash
prueba=$(mktemp -d)
mkdir "$prueba/Descargas"
touch "$prueba/Descargas/nota.txt" "$prueba/Descargas/foto.png" "$prueba/Descargas/video.part"
HOME="$prueba" bash extras/descargas/organizador.sh
find "$prueba/Descargas" -type f
```

Para activarlo en tu cuenta, revisa primero las rutas de destino. Estos comandos instalan el script y las unidades de usuario. El último inicia el temporizador, que puede ejecutar una tarea pendiente inmediatamente.

```bash
install -Dm755 -b extras/descargas/organizador.sh "$HOME/.local/bin/organizador.sh"
install -Dm644 -b -t "$HOME/.config/systemd/user" extras/descargas/organizador-descargas.{service,timer}
systemctl --user daemon-reload
systemctl --user enable --now organizador-descargas.timer
```

Para detener las próximas ejecuciones usa `systemctl --user disable --now organizador-descargas.timer`. Los archivos ya clasificados permanecen en sus carpetas.
