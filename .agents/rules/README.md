# `rules/` — Reglas de Desarrollo

> Cada subdirectorio dentro de `rules/` contiene una regla documentada con
> su alcance y aplicación.

---

## Convención de nomenclatura

```
rules/
├── <nombre-corto>/       ← kebab-case, sin espacios
│   ├── rule.md           ← La regla en sí (metadatos + cuerpo)
│   ├── examples/         ← (opcional) ejemplos de uso
│   └── tests/            ← (opcional) pruebas de la regla
```

## Formato del archivo `rule.md`

El archivo `rule.md` DEBE comenzar con un bloque de metadatos YAML separado
por `---` y contener al menos las secciones **Propósito**, **Alcance**,
**Aplicación** y **Reglas**.

Véase la [regla de ejemplo](memory-bank-context/rule.md) como referencia.

## Cómo se evalúa el alcance

1. **`scope: always`** — El agente aplica la regla en *todas* las interacciones
   con el repositorio, independientemente del archivo que se esté editando.

2. **`scope: file:glob1,glob2`** — El agente comprueba si el archivo
   actual/modificado coincide con alguno de los globs. Si coincide, aplica la regla.

3. **`scope: agent-requested`** — La regla permanece inactiva hasta que el
   usuario o el agente la invoquen explícitamente.