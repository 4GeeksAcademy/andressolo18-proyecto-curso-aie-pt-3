# Project Brief — TrackFlow

> Documento fundacional del proyecto. Describe el negocio, el problema que resuelve y los objetivos de TrackFlow Tech.

---

## 🏢 Descripción del Negocio

**TrackFlow** es una empresa de **entrega de última milla y gestión de almacenes** fundada en **2009 en Los Ángeles, Estados Unidos**. Opera en dos mercados — Estados Unidos y España — con almacenes en Los Ángeles y Zaragoza. Cuenta con aproximadamente **130 empleados** y genera alrededor de **9 millones de euros de facturación anual**.

### Propuesta de valor

TrackFlow existe porque las marcas de e-commerce son buenas fabricando y vendiendo productos, pero no llevándolos hasta la puerta del cliente. TrackFlow lo hace por ellas:

- Almacena su inventario
- Prepara y empaqueta los pedidos
- Los envía a través de una red de transportistas
- Gestiona las devoluciones cuando los productos vuelven

Para las marcas que trabajan con TrackFlow, **toda la operación logística** — desde que se hace un pedido hasta que se entrega o se devuelve — es un problema que resuelve TrackFlow.

### Estructura organizativa

| Área | Responsable | Descripción |
|------|------------|-------------|
| **Dirección Ejecutiva** | Thomas Espinoza (CEO) | Dirección del negocio desde Los Ángeles |
| **Tecnología** | Andrés Kim (CTO) | Equipo técnico en Zaragoza (7 personas) |
| **Operaciones de Almacén** | Ana Whitfield | ~70 operarios + 2 jefes de almacén |
| **Última Milla y Transportistas** | Carlos Vega | 6 coordinadores logísticos |
| **Logística Inversa** | Sofía Ramos | Equipo de 5 personas |
| **Experiencia del Cliente** | Valentina Cruz | 15 agentes en Los Ángeles y Zaragoza |
| **Comercial y Relación con Clientes** | Miguel Torres | 4 account managers + 4 desarrollo de negocio |
| **Personas** | Rafael Sanz | Equipo de 3 personas en Zaragoza |

---

## ❗ Problema que Resuelve

TrackFlow tiene buenos clientes, un equipo de operaciones capacitado y una propuesta de valor clara. **Lo que le falta es la infraestructura para gestionar a escala un negocio logístico en dos países.**

### Problemas actuales

- **Inventario fragmentado:** Los dos almacenes (Los Ángeles y Zaragoza) utilizan sistemas distintos y no comparten una visión común del inventario en tiempo real.
- **Procesos manuales:** La asignación de transportistas, la aprobación de devoluciones, la atención al cliente, los informes ejecutivos y el onboarding de empleados se realizan manualmente sin sistemas de apoyo.
- **Sin datos estructurados:** No existen datos históricos de rendimiento de transportistas, patrones de devoluciones, métricas de atención al cliente ni indicadores de personas por país.
- **Visibilidad nula del CEO:** Los informes semanales se preparan manualmente los domingos por la noche (3-4 horas por director) y entregan datos con 1-2 días de antigüedad.
- **Arquitectura técnica heredada:** Dos WMS distintos, un ERP de principios de los 2010, scripts Python punto a punto sin documentar, bases de datos en dos proveedores cloud diferentes y cero telemetría centralizada.
- **Sin automatización:** El 80% de las consultas de clientes y gran parte de las decisiones operativas podrían automatizarse pero hoy las manejan personas.
- **Onboarding inconsistente:** Cada nueva incorporación aprende sobre la marcha cómo funciona el negocio logístico en dos países, sin un proceso estructurado.
- **Soporte sin cobertura 24/7:** No hay atención fuera del horario de oficina para los clientes.

La consecuencia es que **TrackFlow es más lenta, comete más errores y es menos rentable de lo que debería** — y la distancia crece a medida que la competencia invierte en automatización.

---

## 🎯 Objetivos del Proyecto

Thomas ha creado una unidad interna llamada **TrackFlow Tech** con un mandato claro: **construir los sistemas, las integraciones y las automatizaciones inteligentes** que permitan a TrackFlow funcionar como la empresa logística moderna que necesita ser.

### Objetivos por departamento

#### 🚚 Operaciones de Almacén
- API de inventario unificada que devuelva stock en tiempo real de cualquier SKU en cualquiera de los dos almacenes
- Pipeline de ingesta de pedidos que interprete correos automáticamente
- Dashboard de operaciones de almacén
- Alertas de stock bajo para clientes y equipo de compras

#### 📦 Última Milla y Gestión de Transportistas
- Motor de selección de transportista que recomiende el óptimo según destino, peso y urgencia
- Endpoint de seguimiento unificado que agregue el estado de cualquier transportista
- Portal público de seguimiento para destinatarios
- Dashboard de rendimiento de transportistas

#### 🔄 Logística Inversa
- Motor de aprobación automática de devoluciones con reglas configurables por cliente
- Flujo de recogida automatizado (aprobación → etiqueta → programación con transportista)
- Sistema de inspección asistida por IA (foto → clasificación del estado del producto)
- Dashboard de devoluciones con análisis de patrones

#### 📞 Experiencia del Cliente
- Agente de primera línea que resuelva automáticamente consultas de seguimiento y estado de devoluciones
- Base de conocimiento semántica indexada para RAG
- Sistema de tickets unificado
- Dashboard de CX en tiempo real con análisis de sentimiento
- Soporte multilingüe opcional (español + inglés)

#### 🤝 Comercial y Relación con Clientes
- Integración con CRM con perfiles de cliente unificados
- Informes PDF para clientes generados automáticamente por un agente
- Dashboard de salud de clientes con puntuación de riesgo de renovación
- Alertas de renovación a 90 y 30 días
- Agente comercial que sugiera servicios relevantes a prospectos

#### 🧑‍🤝‍🧑 Personas
- Flujo de incorporación estructurado para equipo corporativo con comprobaciones de comprensión
- Solicitudes de acceso a sistemas automatizadas
- Portal interno de RR. HH. para vacaciones y consulta de políticas
- Dashboard de indicadores de Personas por país
- Agente interno de RR. HH. basado en documentación oficial
- Soporte multilingüe opcional (español + inglés)

#### 💻 Tecnología
- Telemetría y logging centralizados de los dos países
- Pipeline de datos que alimente todos los dashboards de la empresa
- Monitorización en tiempo real con alertas automáticas
- Agente de documentación técnica y tareas de operaciones automatizadas (backups, health checks, notificaciones)

#### 📊 Dirección Ejecutiva
- Dashboard ejecutivo global con KPIs en tiempo real (volumen de envíos, entregas a tiempo, costes, devoluciones, CSAT)
- Informe semanal generado automáticamente cada lunes a las 7:00
- Vistas comparativas por país
- Alertas por umbral
- Asistente de IA en lenguaje natural

---

## 🧠 Retos de IA en TrackFlow

Los retos de inteligencia artificial específicos del proyecto incluyen:

1. **Clasificación de productos devueltos** a partir de imágenes (visión por computadora)
2. **Búsqueda semántica** sobre políticas logísticas en dos idiomas (RAG multilingüe)
3. **Selección inteligente de transportistas** con recomendaciones explicables
4. **Agregador de seguimiento de paquetes** en tiempo real consultando APIs de 8 transportistas distintos
5. **Agente conversacional** para atención al cliente B2B y B2C
6. **Análisis de sentimiento** para detectar clientes frustrados antes de que escalen
7. **Generación automática de informes** ejecutivos y para clientes

---

## 🌐 Stack Tecnológico de Referencia

- **Monorepo** con TypeScript, Node.js y paquetes compartidos
- **Frontend:** Next.js (14+) con TypeScript
- **Backend / APIs:** Node.js con servicios modulares
- **Infraestructura:** Despliegue cloud con CI/CD
- **Datos:** Pipelines ETL, dashboards y almacenamiento estructurado
- **IA:** Agentes, RAG, clasificación de imágenes y procesamiento de lenguaje natural

---

*Documento generado a partir del Briefing interno de TrackFlow — 4Geeks Academy · AI Engineering Track*