#!/usr/bin/env python3
import os
import re
import argparse
import sys

def listar_sufijos_metadatos(metadata_dir):
    """
    Recorre metadata_dir y sus subcarpetas, busca ficheros *.json
    y devuelve el set de sufijos entre el nombre base y '.json'.
    """
    sufijos = set()
    # os.walk recorre root, dirs y files en todas las subcarpetas
    for root, dirs, files in os.walk(metadata_dir):
        for fname in files:
            if not fname.lower().endswith('.json'):
                continue
            m = re.match(r'^(?P<base>.+?)\.(?P<suffix>[^\.]+)\.json$', fname)
            if m:
                sufijos.add(m.group('suffix'))
    return sufijos

def main():
    parser = argparse.ArgumentParser(
        description="Detecta sufijos intermedios en nombres de archivos de metadatos .json"
    )
    parser.add_argument(
        'metadata_dir',
        help='Ruta a la carpeta que contiene los JSON de metadatos'
    )
    args = parser.parse_args()

    if not os.path.isdir(args.metadata_dir):
        print(f"Error: “{args.metadata_dir}” no es una carpeta válida.", file=sys.stderr)
        sys.exit(1)

    sufijos = listar_sufijos_metadatos(args.metadata_dir)
    if not sufijos:
        print("No se encontraron archivos *.json con sufijos reconocibles.")
    else:
        print("Sufijos detectados en los JSON de metadatos:")
        for s in sorted(sufijos):
            print(f"  • {s}")

if __name__ == "__main__":
    main()
