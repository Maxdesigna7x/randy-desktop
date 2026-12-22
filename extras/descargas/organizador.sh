#!/bin/bash
# Adaptación del organizador de Zorin OS
set -eu
shopt -s nullglob nocasematch
[[ ! -L "$HOME/Descargas" ]] || exit 1
cd "$HOME/Descargas"
for dir in GeminiBanana programas documentos audios videos comprimidos modelos_IA imagenes carpetas otros; do
    [[ ! -L $dir ]] || exit 1
    mkdir -p -- "$dir"
done
count=0
for src in *; do
    [[ ! -L $src ]] || continue
    case "$src" in
        *.part|*.crdownload|*.tmp|*.download|*.aria2|*.partial|*.opdownload) continue ;;
    esac
    [[ ! -e $src.aria2 && ! -e $src.part ]] || continue
    if [[ -d $src ]]; then
        case "$src" in
            GeminiBanana|programas|documentos|audios|videos|comprimidos|modelos_IA|imagenes|carpetas|otros) continue ;;
        esac
        dir=carpetas
    elif [[ -f $src ]]; then
        case "$src" in
            organizador.sh) continue ;;
            Gemini_Generated_Image_*|"ChatGPT Image"*) dir=GeminiBanana ;;
            *.deb|*.AppImage|*.exe|*.sh|*.apk|*.dmg) dir=programas ;;
            *.safetensors|*.pt|*.pth|*.gguf|*.pkl|*.fasta) dir=modelos_IA ;;
            *.pdf|*.docx|*.pptx|*.xlsx|*.txt|*.csv|*.json|*.yml|*.ipynb|*.tsv) dir=documentos ;;
            *.mp3|*.wav|*.ogg|*.m4a) dir=audios ;;
            *.mp4|*.mpeg|*.mkv) dir=videos ;;
            *.zip|*.tar|*.gz|*.7z|*.rar|*.xz) dir=comprimidos ;;
            *.jpg|*.jpeg|*.png|*.webp|*.gif|*.svg) dir=imagenes ;;
            *) dir=otros ;;
        esac
    else
        continue
    fi
    stem=$src
    ext=''
    if [[ -f $src && $src == *.* ]]; then
        stem=${src%.*}
        ext=.${src##*.}
    fi
    dest=$dir/$src
    n=1
    while [[ -e $dest || -L $dest ]]; do
        dest="$dir/$stem ($n)$ext"
        ((++n))
    done
    mv -nT -- "$src" "$dest"
    [[ -e $src ]] || ((++count))
done
echo "Elementos organizados: $count"
