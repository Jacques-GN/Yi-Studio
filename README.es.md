<div align="center">
  <h1>YI Studio</h1>
  <p><strong>Un estudio local de producción de vídeo para transformar material sin editar en vídeos editados, revisados y aprobados por una persona.</strong></p>
  <p>
    <a href="README.md">Français</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">简体中文</a> ·
    <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <a href="README.ar.md">العربية</a>
  </p>
  <p>
    <img alt="Estado: desarrollo activo" src="https://img.shields.io/badge/status-active%20development-f59e0b?style=flat-square">
    <img alt="Plataforma: Windows 11" src="https://img.shields.io/badge/platform-Windows%2011-0078D4?style=flat-square">
    <img alt="Documentación en seis idiomas" src="https://img.shields.io/badge/README-6%20languages-2563EB?style=flat-square">
  </p>
  <p>
    <a href="#installation">Empezar</a> · <a href="docs/ARCHITECTURE.md">Arquitectura</a> ·
    <a href="docs/ETAT_ET_ROADMAP.md">Estado y hoja de ruta</a> · <a href="AGENTS.md">Contribuir</a>
  </p>
</div>

> **Estado del proyecto: desarrollo activo.** YI Studio es una herramienta local de producción para Windows 11, no un servicio SaaS. La prioridad actual son los Shorts verticales 9:16; también se admite 16:9. Algunos componentes están operativos y otros siguen siendo candidatos o están pendientes de desarrollo. Este README distingue claramente esos estados.

## Descripción

YI Studio ayuda al creador a pasar de una grabación original a un montaje que se puede revisar: transcripción y montaje preliminar, plan de edición, subtítulos y elementos visuales, renderizado, controles de calidad y revisión humana. El creador conserva el control editorial y creativo. La exportación final y cualquier publicación requieren su aprobación.

El repositorio reúne dos partes complementarias:

- **Paquete de flujos de trabajo** (`skills/`, `agents/`): procedimientos y roles para las etapas de producción.
- **Estudio `yi`** (`bin/yi`, `yi/`): comandos locales, contratos de datos, edición, renderizado, revisión y controles.

Todavía no es una plataforma en la nube, un editor de vídeo generalista ni un sistema de publicación automatizada. El objetivo inmediato es ofrecer un flujo local, reproducible y verificable para vídeos cortos.

## Qué ofrece el repositorio

| Componente | Función | Estado documentado |
|---|---|---|
| Flujos `skills/` y `agents/` | Iniciar un proyecto, escribir, hacer montaje preliminar, editar, empaquetar, preparar miniaturas, finalizar y distribuir | El paquete existe; cada flujo tiene su propio alcance |
| Comando `yi` | Instalar y verificar herramientas, inspeccionar proyectos de vídeo, analizar material, ensamblar y comprobar un montaje | Implementado en `bin/yi` y `yi/` |
| Contratos del proyecto | Guardar el estado, las decisiones humanas, la transcripción, las escenas y las elecciones de edición en archivos versionables | Documentados en [`docs/CONTRAT.md`](docs/CONTRAT.md) |
| Renderizado y runtimes | Componer escenas y generar vídeo con las herramientas de renderizado adecuadas | Motion DOM y FFmpeg disponibles y probados; Remotion y HyperFrames siguen siendo candidatos |
| Mesa de revisión local | Previsualizar una versión en el navegador y enviar comentarios con código de tiempo | `yi regie`, servido en `127.0.0.1` |
| Orquestador API | Usar un modelo gratuito o de pago para algunas tareas de agente, con configuración explícita | Opcional; se configura con variables de entorno |

### Flujo de producción

```mermaid
flowchart LR
    A["Material de vídeo"] --> B["Transcripción<br/>y montaje preliminar"]
    B --> C["Escenas<br/>y decisiones"]
    C --> D["Edición<br/>y renderizado"]
    D --> E["Controles<br/>y revisión"]
    E --> F["Exportación aprobada<br/>9:16 / 16:9"]
```

1. **Preparar el proyecto.** `yi` lee y actualiza el estado del proyecto de vídeo.
2. **Analizar el material.** La transcripción local con whisper.cpp y las herramientas de montaje preliminar ayudan a localizar palabras y fragmentos que deben revisarse. Las decisiones editoriales quedan registradas.
3. **Describir el montaje.** `scenes.json` contiene las escenas y los elementos; las tarjetas de `etat.json` y `reponses/` registran las decisiones humanas.
4. **Ensamblar y renderizar.** El ensamblador prepara las pistas y los elementos. El selector de runtime tiene en cuenta las necesidades de cada escena y los motores realmente disponibles y probados; no debe ocultar la falta de un motor mediante una alternativa degradada.
5. **Comprobar y revisar.** Los controles técnicos miden el resultado; la mesa de revisión permite enviar comentarios con código de tiempo. Los controles automáticos no sustituyen la aprobación creativa.
6. **Exportar.** El flujo puede producir formatos 9:16 y 16:9. La aprobación humana sigue siendo obligatoria antes de la entrega o publicación.

### Contratos y estructura del proyecto de vídeo

La carpeta de trabajo sigue un contrato versionado, no una colección improvisada de archivos:

- `projet.json` describe el proyecto.
- `etat.json` y `reponses/` registran las etapas y las tarjetas/respuestas de decisión.
- `mots.json` puede contener una transcripción palabra por palabra.
- `scenes.json` describe el plan de edición, los tiempos, los formatos, el sonido y los elementos.
- `realisation.json` puede contener decisiones relacionadas con la realización.
- Las etapas y versiones conservan sus resultados para facilitar la reanudación del trabajo y la revisión.

Las estructuras y reglas detalladas están en [`docs/CONTRAT.md`](docs/CONTRAT.md).

## Controles de calidad y revisión humana

El proyecto separa las comprobaciones medibles del juicio creativo:

- **Técnico:** existencia y propiedades del archivo, formato, códec, dimensiones, frecuencia de imagen, duración y pistas.
- **Audio:** sincronización, sonoridad, picos, clipping y cortes.
- **Visual:** fotogramas negros, congelaciones, destellos, desbordamientos, legibilidad y zonas seguras.
- **Creativo:** ritmo, coherencia, fidelidad a la referencia y pertinencia de las decisiones; estos aspectos requieren revisión humana.

La mesa de revisión local reúne el reproductor, la transcripción y los comentarios con código de tiempo. El creador puede aprobar una versión o pedir cambios, diferenciar los comentarios sobre este vídeo de los comentarios sobre el estilo y confirmar el envío. Por tanto, la revisión es un punto de decisión del flujo, no solo un reproductor de vídeo. Superar un control automático no significa que el montaje esté aprobado.

<a id="installation"></a>
## Instalación

**Plataforma documentada:** Windows 11 con PowerShell. Requisitos: Python 3.11 o posterior, Node.js, Git, y `ffmpeg` y `ffprobe` disponibles en `PATH`.

```powershell
cd C:\TD\Python\Yi-studio
python bin\yi installer
python bin\yi installer --verifier
```

El instalador prepara las herramientas gestionadas por el proyecto. Algunos runtimes o modelos pueden requerir configuración adicional; consulta [`docs/OUTILS.md`](docs/OUTILS.md) y [`INSTALLATION.md`](INSTALLATION.md). El tiempo de instalación depende del equipo y de los modelos necesarios.

## Inicio rápido

Desde la raíz del repositorio, algunos comandos habituales son:

```powershell
python bin\yi creer .\travail\demo --titre "Demo" --chaine "mi-canal"
python bin\yi etat .\travail\demo
python bin\yi derush analyser .\travail\demo rushes/prise.mp4
python bin\yi monter plan .\travail\demo --format <id-formato>
python bin\yi monter valider .\travail\demo
python bin\yi monter assembler .\travail\demo
python bin\yi monter controler .\travail\demo
python bin\yi regie .\travail\demo
```

Este ejemplo muestra el orden general, no una ejecución sin intervención: algunas etapas pueden necesitar archivos, respuestas a tarjetas o aprobación. `<id-formato>` debe corresponder a un formato que exista en el proyecto; ejecuta `python bin\yi monter formats` para consultar los disponibles. `monter controler` comprueba las condiciones de revisión; `regie` inicia el servidor local y abre la página de revisión. Los comandos y formatos pueden cambiar; consulta `python bin\yi --help` y los contratos.

En la mesa de revisión, el creador puede previsualizar el montaje, recorrer la transcripción y asociar comentarios a un código de tiempo. Los comentarios se confirman antes de enviarse. El servidor está diseñado para uso local; no lo expongas a una red sin evaluar las consecuencias.

### Orquestador API (opcional)

El orquestador se puede iniciar por separado:

```powershell
python yi_agent.py --travail micadena
```

Admite un modo gratuito o de pago, configurado mediante las variables de entorno previstas por el proyecto. Ejemplo ficticio para un archivo `.env` local:

```dotenv
YI_MODE=gratuit
GRATUIT_FOURNISSEUR=openrouter
GRATUIT_MODELE=your-model:free
OPENROUTER_API_KEY=your-key
```

Elige un único modo y proveedor cada vez. Una solicitud a un proveedor externo puede transmitir el contenido necesario para atenderla: no envíes medios, textos ni información sensible sin autorización explícita. No guardes nunca una clave real en el repositorio.

## Verificación y pruebas

Las pruebas disponibles incluyen pruebas de Python y recorridos de navegador. Desde la raíz del repositorio:

```powershell
python -m unittest discover -s tests
node --test tests/test_regie_navigateur.cjs
```

La prueba de navegador requiere las herramientas y dependencias correspondientes. Ejecuta las pruebas en el equipo de destino antes de afirmar que pasan: los resultados pueden variar según los runtimes instalados y el hardware.

Para inspeccionar los runtimes:

```powershell
python bin\yi runtime etat
python bin\yi runtime choisir --besoins module_dom,sous_titres_mots
```

## Estado, límites y hoja de ruta

- **Presente en el repositorio:** paquete de flujos de trabajo, comando Python `yi`, contrato de proyecto de vídeo, transcripción/montaje preliminar, ensamblaje, controles y mesa de revisión local.
- **Renderizado:** el motor Motion DOM del estudio y FFmpeg están disponibles y probados. Se han renderizado kits de demostración de Remotion y HyperFrames, pero esos motores no están conectados al selector de runtime ni se han verificado en otros equipos.
- **Límite importante:** un ciclo de producción real todavía no demuestra todas las capacidades de motion design avanzado (interfaces animadas, inserts y composiciones elaboradas). Los subtítulos por sí solos no demuestran ese nivel de producción.
- **Pendiente de construir o demostrar:** varias capacidades de la visión y la hoja de ruta, como adaptadores de imágenes/investigación y un ciclo real con motion design avanzado.

En la documentación del proyecto, **detectado** significa que se encontró una herramienta, **disponible** que se puede ejecutar en el equipo, **probado** que se ejecutó un caso concreto y **operativo** que su calidad y estabilidad son adecuadas para el caso de uso. Encontrar una herramienta no demuestra que haya alcanzado los estados siguientes.

Consulta [`docs/ETAT_ET_ROADMAP.md`](docs/ETAT_ET_ROADMAP.md), [`docs/VISION.md`](docs/VISION.md) y [`docs/REGISTRE_CAPACITES.md`](docs/REGISTRE_CAPACITES.md) para conocer el estado y las prioridades actualizadas.

## Privacidad y principios de producción

- **Prioridad local:** el objetivo es procesar los medios en el equipo local. Una integración o solicitud externa no es automáticamente inocua.
- **Consentimiento antes de transferir:** obtén autorización explícita antes de enviar medios, datos personales o contenido del proyecto a un servicio externo y comprueba sus costes y políticas.
- **Secretos:** guarda las claves en un `.env` local ignorado por Git; usa `.env.example` como plantilla sin valores reales.
- **Aprobación humana:** las decisiones editoriales y creativas, la exportación final y cualquier publicación permanecen bajo el control del creador.
- **Fuentes y licencias:** atribuye los recursos y comprueba las licencias de los componentes de terceros en [`THIRD_PARTY.md`](THIRD_PARTY.md).

## Mapa del repositorio

```text
bin/yi                 Punto de entrada de la CLI
yi/                    Núcleo del estudio: montaje preliminar, edición, renderizado, revisión y runtimes
yi_agent.py            Orquestador API opcional
skills/                Flujos de producción y guías de estilo
agents/                Roles especializados del paquete
tests/                 Pruebas unitarias y de navegador
docs/                  Visión, arquitectura, contratos, herramientas, estado y referencias
cycle_reel/            Ejemplo versionado de un ciclo de producción
```

## Documentación y contribuciones

- [Visión y principios](docs/VISION.md)
- [Arquitectura del repositorio](docs/ARCHITECTURE.md) · [contrato del proyecto de vídeo](docs/CONTRAT.md)
- [Instalación y herramientas](INSTALLATION.md) · [herramientas y portabilidad](docs/OUTILS.md)
- [Estado actual y hoja de ruta](docs/ETAT_ET_ROADMAP.md) · [registro de capacidades](docs/REGISTRE_CAPACITES.md)
- [Instrucciones para agentes y colaboradores](AGENTS.md)
- [Atribución y licencias de terceros](THIRD_PARTY.md)

Antes de modificar el proyecto, lee [`AGENTS.md`](AGENTS.md) y después los documentos relacionados con el cambio. Distingue las capacidades verificadas de las candidatas y de los elementos de la hoja de ruta; actualiza la documentación y las pruebas pertinentes con cada cambio.
