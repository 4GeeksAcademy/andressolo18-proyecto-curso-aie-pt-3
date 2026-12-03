---
title: "Convenciones para Agentes Python"
description: "Estándares de estructura, pruebas y documentación para agentes Python en agents/."
scope: "file:agents/**/*.py"
version: "1.0.0"
updated: "2026-12-02"
---

# Convenciones para Agentes Python

## Propósito

Estandarizar el desarrollo de agentes Python dentro del monorepo, siguiendo
el patrón establecido en `agents/_template/` y asegurando que cada agente
sea autónomo, testeable y esté documentado.

## Alcance

- **Condición de activación:** `file:agents/**/*.py` — el agente DEBE cargar
  esta regla cuando cree o modifique archivos `.py` dentro de `agents/`.
- **Archivos afectados:** todos los archivos `*.py` bajo `agents/`.

## Aplicación

Cuando se trabaje en agentes Python, se DEBEN seguir las siguientes reglas.

## Reglas detalladas

### R3.1 — Estructura de directorio

Cada agente DEBE seguir esta estructura:

```
agents/<nombre-agente>/
├── __init__.py          ← (opcional) hace el directorio un paquete
├── agent.py             ← Lógica principal del agente
├── README.md            ← Documentación del agente
├── README.es.md         ← Versión en español
├── requirements.txt     ← (opcional) dependencias adicionales
├── config/
│   └── default.yaml     ← (opcional) configuración por defecto
└── tests/
    ├── __init__.py
    ├── test_agent.py    ← Pruebas unitarias del agente
    └── README.md        ← Documentación de cómo ejecutar las pruebas
```

### R3.2 — Punto de entrada

El archivo `agent.py` DEBE exponer una función o clase principal que
pueda ser importada o ejecutada directamente. Usar el patrón:

```python
def run(input_data: dict, config: dict | None = None) -> dict:
    \"\"\"Punto de entrada principal del agente.

    Args:
        input_data: Datos de entrada con los que el agente debe trabajar.
        config: Configuración opcional que overridea la configuración por defecto.

    Returns:
        Dict con los resultados del agente.
    \"\"\"
    ...
    return {"status": "ok", "result": ...}


if __name__ == "__main__":
    # Ejecución directa para pruebas rápidas
    import json, sys
    data = json.loads(sys.stdin.read()) if not sys.stdin.isatty() else {}
    print(json.dumps(run(data), indent=2))
```

### R3.3 — Documentación mínima del README

Cada `README.md` de agente DEBE contener:

- **Goal**: qué problema resuelve el agente.
- **Capabilities**: qué sabe hacer (lista de acciones/funcionalidades).
- **Input / Output**: formato esperado y devuelto.
- **Knowledge sources**: qué archivos de memoria o bancos de conocimiento usa.
- **Available tools**: qué herramientas (funciones/APIs) puede invocar.
- **How to test**: comando para ejecutar las pruebas.

### R3.4 — Pruebas

- Las pruebas DEBEN usar `pytest`.
- Cada agente DEBE tener al menos una prueba unitaria y una prueba de
  integración mínima.
- Las pruebas NO DEBEN depender de APIs externas que requieran
  autenticación; usar fixtures o mocks.
- Comando para ejecutar: `cd agents/<nombre-agente> && python -m pytest tests/ -v`

### R3.5 — Herramientas reutilizables

Si el agente necesita lógica compartida (conexión a base de datos,
llamadas a API internas, validadores), DEBE colocarla en `agents/tools/`
y documentarla allí, no duplicarla en cada agente.

## Compatibilidad con el template

Esta regla complementa el esqueleto generado desde `agents/_template/`.
Tras copiar el template para un nuevo agente:

1. Renombrar la clase/función en `agent.py`.
2. Completar el README.md con la información específica del agente.
3. Añadir pruebas en `tests/`.
4. Si se necesitan herramientas nuevas, crearlas en `agents/tools/`.

## Ejemplos de uso

```
❌ Se crea agents/mi-agente/script.py sin README ni tests.
   → Falta documentación y verificabilidad.

✅ Se usa agents/_template/ como base, se completa README.md y tests/.
   → El agente es autónomo y cualquier persona puede entenderlo y probarlo.

❌ Se duplica una conexión a base de datos en agent.py mediante lógica
   copiada de otro agente.
   -> Duplicación. Debe ir en agents/tools/db_connector.py.

✅ Se crea la herramienta en agents/tools/db_connector.py y se importa.
   -> Reutilizable por todos los agentes.
```