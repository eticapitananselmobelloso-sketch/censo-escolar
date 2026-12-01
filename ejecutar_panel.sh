#!/bin/bash
# E.T.I. Capitán Anselmo Belloso - Lanzador del Sistema de Gestión Escolar HTML (Puerto 8088)
DIR="/home/rafa/Escritorio/censo-escolar"
cd "$DIR"

# Activar entorno virtual si existe
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Verificar si el servidor en puerto 8088 ya está corriendo
if ! lsof -i :8088 > /dev/null 2>&1; then
    nohup python3 servidor_gestion.py > /tmp/servidor_gestion.log 2>&1 &
    sleep 1.5
fi

# Abrir el navegador en el portal HTML de gestión en puerto 8088
if which xdg-open > /dev/null 2>&1; then
    xdg-open "http://localhost:8088"
elif which google-chrome > /dev/null 2>&1; then
    google-chrome "http://localhost:8088"
elif which firefox > /dev/null 2>&1; then
    firefox "http://localhost:8088"
fi
