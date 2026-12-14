# WebExtract Studio 1.0.0 · Español

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md)

## Extracción de páginas autorizadas

Selecciona filas de tablas o listas HTML estáticas en la interfaz en persa. Revisa los campos y exporta a Excel, CSV o JSONL. SQLite conserva el avance por página y elimina duplicados. La programación solo funciona con la aplicación abierta.

## Instalación y prueba

**1.** Descarga y descomprime el código de un repositorio de confianza. Desde la raíz, crea un entorno virtual con Python 3.11.

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

Activa el entorno, instala las dependencias fijadas y el navegador. La primera descarga requiere Internet. Usa una carpeta que aún no exista.

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** La demostración local genera tres registros únicos. El primer comando abre la interfaz. Usa el segundo solo para reanudar una tarea interrumpida con el mismo proyecto y directorio.

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

Respeta los permisos y las reglas de robots. Las copias no se cifran. El envío a modelos externos requiere autorización expresa. Windows sigue pendiente de validación.

> [!WARNING]
> ⚠️ **Exención de responsabilidad y uso comercial:**
> Este proyecto es una iniciativa personal independiente con fines exclusivamente educativos, científicos y académicos. Toda explotación comercial, reproducción industrial o integración en sistemas lucrativos requiere autorización previa, expresa y escrita del editor original y del titular de los recursos. El autor no responde del uso ajeno a la investigación ni de la comercialización no autorizada.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
