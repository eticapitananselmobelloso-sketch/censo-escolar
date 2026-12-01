#!/bin/bash
# E.T.I. Capitán Anselmo Belloso - Lanzador del Sistema Institucional
cd "$(dirname "$0")"
source venv/bin/activate
python panel_control.py
