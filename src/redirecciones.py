# Redirecciones 301 de TODAS las URL de la web anterior (WordPress, sitemap de dic-2026: 113 URL)
# a su equivalente en la web nueva, para conservar el posicionamiento.
# Formato: URL antigua -> (idioma, ruta neutra en español). '' = portada de ese idioma.
# Si el idioma aún no está publicado (build sin --idiomas), se redirige a la versión española.
# Las URL que coinciden exactamente con una nueva (p. ej. /aviso-legal/, /contacto/, /en/privacy-policy/) no se tocan.

B = 'blog-pistas-de-padel/'
REDIR_ANTIGUAS = {
    # Portadas de idioma (solo se redirigen si ese idioma aún no está publicado)
    '/en/': ('en', ''), '/fr/': ('fr', ''), '/it/': ('it', ''),
    # --- Español ---
    '/contexto-ambiental/': ('es', 'quienes-somos/'),
    '/declaracion-de-accesibilidad/': ('es', 'aviso-legal/'),
    '/empresa-construccion-pistas-de-padel/': ('es', 'quienes-somos/'),
    '/ficha-berilio/': ('es', 'pistas/berilio-pro/'),
    '/ficha-tecnica-berilio-panoramic/': ('es', 'pistas/berilio-panoramic/'),
    '/ficha-berilio-super-panoramic/': ('es', 'pistas/berilio-full-panoramic/'),
    '/mapa/': ('es', 'proyectos-pistas-padel/'),
    '/montaje-pistas-de-padel/': ('es', 'quienes-somos/'),
    '/padel-trend-expo/': ('es', ''),
    '/politica-de-calidad-y-medioambiente/': ('es', 'quienes-somos/'),
    '/politica-de-cookies-ue/': ('es', 'politica-de-cookies/'),
    '/politica-privacidad/': ('es', 'politica-de-privacidad/'),
    '/presupuesto-pistas-padel/': ('es', 'configurador-pista-padel-3d/'),
    '/tipos-pistas-de-padel/': ('es', B + 'pista-panoramica-o-normal/'),
    # (los 4 artículos del blog en español se redirigen desde ARTICULOS[...]['antiguo'] en blog.py)
    # --- Inglés ---
    '/en/blog-padel-courts/': ('en', B),
    '/en/company-installation-padel-courts/': ('en', 'quienes-somos/'),
    '/en/contact-gimpadel/': ('en', 'contacto/'),
    '/en/datasheet-berilio/': ('en', 'pistas/berilio-pro/'),
    '/en/datasheet-berilio-panoramic/': ('en', 'pistas/berilio-panoramic/'),
    '/en/datasheet-berilio-super-panoramic/': ('en', 'pistas/berilio-full-panoramic/'),
    '/en/environmental-context/': ('en', 'quienes-somos/'),
    '/en/installation-padel-courts/': ('en', 'quienes-somos/'),
    '/en/legal-warning/': ('en', 'aviso-legal/'),
    '/en/padel-court/most-common-mistakes-when-choosing-your-padel-court/': ('en', B + 'errores-al-elegir-pista-de-padel/'),
    '/en/padel-court/padel-court-manufacture/': ('en', B + 'como-se-fabrica-una-pista-de-padel/'),
    '/en/padel-courts-budget/': ('en', 'configurador-pista-padel-3d/'),
    '/en/padel-in-the-world/export-padel-courts/': ('en', B + 'exportacion-pistas-de-padel/'),
    '/en/padel-in-the-world/world-padel-tour-and-the-internationalization-of-padel-tennis/': ('en', B + 'internacionalizacion-del-padel/'),
    '/en/privacy-policy/': ('en', 'politica-de-privacidad/'),
    '/en/quality-and-environment-policy/': ('en', 'quienes-somos/'),
    '/en/types-of-padel-courts/': ('en', B + 'pista-panoramica-o-normal/'),
    # --- Francés ---
    '/fr/avis-juridique/': ('fr', 'aviso-legal/'),
    '/fr/berilio-panoramic-2/': ('fr', 'pistas/berilio-panoramic/'),
    '/fr/blog-fr/': ('fr', B),
    '/fr/contact/': ('fr', 'contacto/'),
    '/fr/contexte-environnemental/': ('fr', 'quienes-somos/'),
    '/fr/devi/': ('fr', 'configurador-pista-padel-3d/'),
    '/fr/erreur/': ('fr', ''),
    '/fr/experts-en-terrains-de-padel/': ('fr', 'quienes-somos/'),
    '/fr/fiche-technique-berilio/': ('fr', 'pistas/berilio-pro/'),
    '/fr/fiche-technique-berilio-panoramic/': ('fr', 'pistas/berilio-panoramic/'),
    '/fr/modeles-de-terrains-pour-jouer-au-meilleur-padel/': ('fr', ''),
    '/fr/padel-trend-expo-form/': ('fr', ''),
    '/fr/politique-de-qualite-et-denvironnement/': ('fr', 'quienes-somos/'),
    '/fr/politique-de-confidentialite/': ('fr', 'politica-de-privacidad/'),
    '/fr/projets/': ('fr', 'proyectos-pistas-padel/'),
    '/fr/sin-categoria-fr/exporter-des-courts-de-padel/': ('fr', B + 'exportacion-pistas-de-padel/'),
    '/fr/sin-categoria-fr/fabrication-des-terrains-de-padel/': ('fr', B + 'como-se-fabrica-una-pista-de-padel/'),
    '/fr/sin-categoria-fr/le-world-padel-tour-et-linternationalisation-du-tennis-de-padel/': ('fr', B + 'internacionalizacion-del-padel/'),
    '/fr/sin-categoria-fr/les-erreurs-les-plus-frequentes-lors-du-choix-dun-terrain-de-padel/': ('fr', B + 'errores-al-elegir-pista-de-padel/'),
    # --- Italiano ---
    '/it/avviso-legale/': ('it', 'aviso-legal/'),
    '/it/blog-campi-di-padel/': ('it', B),
    '/it/campi-di-padel/gli-errori-piu-comuni-nella-scelta-del-campo-da-padel/': ('it', B + 'errores-al-elegir-pista-de-padel/'),
    '/it/campi-di-padel/produzione-di-campi-da-padel/': ('it', B + 'como-se-fabrica-una-pista-de-padel/'),
    '/it/contatto-gimpadel/': ('it', 'contacto/'),
    '/it/contesto-ambientale/': ('it', 'quienes-somos/'),
    '/it/impresa-costruzione-campi-di-padel/': ('it', 'quienes-somos/'),
    '/it/installazione-campi-padel/': ('it', 'quienes-somos/'),
    '/it/padel-nel-mondo/esportazione-di-campi-da-padel/': ('it', B + 'exportacion-pistas-de-padel/'),
    '/it/padel-nel-mondo/world-padel-tour-e-linternazionalizzazione-del-padel-tennis/': ('it', B + 'internacionalizacion-del-padel/'),
    '/it/politica-della-qualita-e-del-medioambiente/': ('it', 'quienes-somos/'),
    '/it/politica-di-privacy/': ('it', 'politica-de-privacidad/'),
    '/it/preventivi-campi-di-padel/': ('it', 'configurador-pista-padel-3d/'),
    '/it/scheda-tecnica-berillio/': ('it', 'pistas/berilio-pro/'),
    '/it/tipi-campi-di-padel/': ('it', B + 'pista-panoramica-o-normal/'),
    '/it/scheda-tecnica-berillio-panoramic/': ('it', 'pistas/berilio-panoramic/'),
    '/it/scheda-tecnica-berillio-super-panoramic/': ('it', 'pistas/berilio-full-panoramic/'),
    # --- Fichas de proyectos con equivalente directo (van antes de la regla por prefijo) ---
    '/proyecto/arosa-padel-i-floating-padel-court/': ('es', 'plataforma-flotante-pista-padel/'),
    '/en/proyecto/floating-padel-arosa/': ('en', 'plataforma-flotante-pista-padel/'),
    '/fr/proyecto/arosa-padel-i-terrain-de-padel-flottant/': ('fr', 'plataforma-flotante-pista-padel/'),
}
# Resto de fichas de proyectos (portfolio): a la página de proyectos de su idioma (regla por prefijo): todas a la portada de su idioma, sección de proyectos (regla por prefijo)
REDIR_PREFIJOS = [('es', 'proyecto'), ('en', 'en/proyecto'), ('fr', 'fr/proyecto'), ('it', 'it/proyecto')]

def _destino(lang, ruta):
    """URL nueva; si esa página no existe en este build (idioma sin publicar), la española."""
    for l in (lang, 'es'):
        p = loc(ruta, l)
        if os.path.exists(os.path.join(OUT, p, 'index.html')) or (p == '' and os.path.exists(os.path.join(OUT, 'index.html'))):
            return '/' + p
    return '/'

def redirecciones_htaccess():
    lin = []
    for old, (lang, ruta) in REDIR_ANTIGUAS.items():
        new = _destino(lang, ruta)
        if new != old:
            lin.append(f'RedirectMatch 301 ^{re.escape(old.rstrip("/"))}/?$ {new}')
    for lang, pre in REDIR_PREFIJOS:
        new = _destino(lang, 'proyectos-pistas-padel/')
        lin.append(f'RedirectMatch 301 ^/{pre}(/.*)?$ {new}')
    return '\n'.join(lin)
