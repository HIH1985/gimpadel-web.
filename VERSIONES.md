# Historial de versiones — web GIMPADEL

Cada versión queda guardada en el historial (git) con una etiqueta y, además, en el historial de la vista previa (artifact).
Para volver a una versión anterior basta con decir «vuelve a la v1» (o la que sea).

| Versión | Fecha | Qué cambió | Vista previa (artifact) |
|---|---|---|---|
| v1-7-idiomas | 11/12/2026 | Web completa en ES, EN, DE, FR, IT, NL y RU con selector de idioma | 1796998570-078a |
| v2-menu-minimalista | 11/12/2026 | Menú de 4 productos (Pistas de pádel, Cubiertas, Plataforma, Accesorios) + nueva página de Accesorios en 7 idiomas | 1797000746-bb7e |

## Modo de trabajo
Mientras se termina la web se trabaja **solo en español** (`python3 src/build.py`): sin selector de idioma ni hreflang.
Las traducciones hechas se conservan en `src/i18n/`. Al terminar: `python3 src/build.py --idiomas` y se traduce solo lo nuevo
(`python3 src/i18n.py extract` indica cuántos textos faltan por idioma).
