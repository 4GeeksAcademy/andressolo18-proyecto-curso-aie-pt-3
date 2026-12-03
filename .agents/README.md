# `.agents/` — Reglas para Agentes de IA

> Directorio de reglas de desarrollo que los asistentes de IA cargan automáticamente
> según su alcance y condición de activación.

---

## 📁 Estructura

```
.agents/
├── README.md                 ← Este archivo (índice y convención)
├── rules/                    ← Reglas documentadas
│   ├── README.md             ← Explicación del sistema de reglas
│   ├── memory-bank-context   ← [Siempre activa] Contexto obligatorio del proyecto
│   │   └── rule.md
│   └── nextjs-ui             ← [Por patrón: uis/**/*] Convenciones UI
│       └── rule.md
```

## ⚙️ Formato de cada regla

Cada regla incluye un bloque YAML de metadatos al inicio:

```yaml
---
title: "Nombre descriptivo de la regla"
description: "Breve resumen de su propósito"
scope: "always" | "file:glob1,glob2" | "agent-requested"
version: "1.0.0"
updated: "2026-12-02"
---
```

| Valor `scope` | Significado |
|---------------|-------------|
| `always` | El agente DEBE cargar y seguir esta regla en todo momento. |
| `file:glob1,glob2` | El agente DEBE cargar la regla cuando toque archivos que coincidan con el glob. |
| `agent-requested` | El agente DEBE cargar la regla solo cuando el usuario o el contexto lo soliciten explícitamente (ej. "aplica la regla de revisión de seguridad"). |

---

## 📋 Reglas actuales

| Regla | Alcance | Propósito |
|-------|---------|-----------|
| [`rules/memory-bank-context/rule.md`](rules/memory-bank-context/rule.md) | `always` | Lectura obligatoria de memoria del proyecto antes de editar |
| [`rules/nextjs-ui-conventions/rule.md`](rules/nextjs-ui-conventions/rule.md) | `file:uis/**/*` | Convenciones específicas de Next.js App Router |
| Comunes · Python | `file:agents/**/*.py` | Convenciones para desarrollo de agentes Python |

---

> **TrackFlow Tech — 4Geeks Academy · AI Engineering Track**
> *Convención de reglas para asistentes de IA.*