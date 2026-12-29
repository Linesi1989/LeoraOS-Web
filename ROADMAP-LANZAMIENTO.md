# Plan Maestro de Lanzamiento · Ecosistema LeoraOS (PC + Linux Stores + Web + Redes + Android)

> **Principio rector:** Coste `0 €/mes` en infraestructura, 100% reproducible, modular y con verificacion real en cada fase antes de pasar a la siguiente.

---

## Fase 1 — Tiendas de Linux + Web Oficial con ISO en Google Drive
**Objetivo:** Que cualquier usuario de Linux pueda instalar las LeoraApps desde tiendas/repositorios oficiales o descargar la ISO completa desde la web estilo Apple.

| # | Entregable | Estado | Detalle tecnico |
|---|---|---|---|
| 1.1 | **9 paquetes `.deb` auditados** (`runtime`, `finder`, `tv`, `music`, `spotlight`, `brisadock`, `aitana`, `shorts-studio`, `mobile-hub`) | **Hecho** | 0 errores de sintaxis, 0 rutas `/home/leonardo`, 0 conflictos, `SHA256SUMS.txt` listo. |
| 1.2 | **Repositorio APT oficial gratis** (`site/apt/`) | **Hecho** | Generado con firma GPG 3072-bit real (`InRelease`, `Release.gpg`, `leoraos-archive-keyring.gpg`), `Packages.gz` y `setup-leora-apt.sh` verificados con `gpgv`. |
| 1.3 | **Empaquetado para tiendas Linux (Flathub + Snap + AUR)** | **Hecho** | Generados 8 manifiestos Flathub + 8 XML AppStream (`.metainfo.xml`), 9 `PKGBUILD` (AUR) y 8 `snapcraft.yaml` + guía en `stores/GUIA-TIENDAS-LINUX.md`. |
| 1.4 | **ISO oficial en Google Drive + descarga directa** | **Conector listo** | Falta solo subir tu `.iso` a Google Drive y ejecutar `scripts/set_google_drive_iso.py "<URL_DRIVE>" --iso <ruta.iso>`. |
| 1.5 | **Despliegue gratis de la web estilo Apple (`0 €/mes`)** | **Listo para publicar** | Añadidos `.github/workflows/deploy-pages.yml` (GitHub Pages) y `site/_headers` (Cloudflare Pages). |

**Criterio de salida Fase 1:** Web publica online con HTTPS, enlace directo funcional a la ISO en Google Drive, repositorio APT instalable en 1 comando y manifiestos de Flathub/AUR validados.

---

## Fase 2 — Publicacion y Publicidad de LeoraOS en Redes
**Objetivo:** Dar visibilidad mundial a LeoraOS y a las LeoraApps individuales usando tus propias herramientas locales (`ShortsStudio` + demos reales).

| # | Entregable | Estado | Detalle tecnico |
|---|---|---|---|
| 2.1 | **Kit de Prensa y Lanzamiento (`LeoraOS-Web/marketing/`)** | Pendiente | Capturas HD Dia/Noche (desktop + apps + movil), GIFs cortos de Liquid Glass / Cover Flow / Aitana / LeoraMusic Cast y ficha tecnica en ES y EN. |
| 2.2 | **Serie de Videos en YouTube / Shorts / TikTok / Reels** | Pendiente | Producir 5 Shorts + 1 video largo de presentacion usando `ShortsStudio` (*"Cree mi propio sistema operativo Linux estilo Apple con IA local gratis"*). |
| 2.3 | **Publicacion coordinada en comunidades clave** | Pendiente | Posts adaptados (sin spam) para **Reddit** (`r/linux`, `r/unixporn`, `r/kde`, `r/selfhosted`), **Product Hunt**, **Hacker News (Show HN)**, **X/Twitter** y **LinkedIn**. |
| 2.4 | **GitHub Releases + README escaparate** | Pendiente | Repositorio publico con badges, capturas, guia rapida de 1 linea y descargas directas espejo. |

**Criterio de salida Fase 2:** Campana publicada en YouTube + comunidades Linux/Tech apuntando directamente a la web oficial y a las descargas de apps/ISO.

---

## Fase 3 — Suite de APKs de todas las LeoraApps
**Objetivo:** Llevar el ecosistema LeoraOS a Android (telefonos, tablets y Android TV) con APKs instalables reales.

| # | App Android (APK) | Estado | Funcion principal |
|---|---|---|---|
| 3.1 | **`LeoraTV-Android-TV.apk`** | **Ya compilada** (`5.2 MB` en `leoos-build/apks/`) | Cine, TV en vivo y receptor LeoCast para Android / Android TV. |
| 3.2 | **`LeoraCompanion.apk`** | Base PWA lista (`site/mobile/`) -> compilar APK | Continuidad PC <-> Android (Portapapeles Universal, Handoff, LeoraDrop, Mando Multimedia, Temas). |
| 3.3 | **`LeoraMusic-Android.apk`** | Por crear | Reproductor movil + letras `.lrc` + mando remoto de LeoraMusic PC y Chromecast/Nest. |
| 3.4 | **`LeoraFinder-Drop.apk`** | Por crear | Explorador movil + envio instantaneo Wi-Fi hacia/desde LeoraFinder en PC. |
| 3.5 | **`LeoraAitana-Android.apk`** | Por crear | Asistente de voz/texto conectado al motor local de Aitana en tu LeoraPC (Wi-Fi / Tailscale). |
| 3.6 | **`LeoraDeck-Android.apk`** | Por crear (servidor PC ya listo) | Stream Deck tactil a pantalla completa para controlar tu LeoraPC. |
| 3.7 | **`LeoraNotes-Calendar.apk`** | Por crear | Notas y calendario sincronizados con LeoraPC sin nube obligatoria. |

> **Estrategia de compilacion `0 €/mes`:** Compilar todas las APKs firmadas mediante **GitHub Actions (Android SDK gratuito en la nube)** o instalando OpenJDK + Android Command-Line Tools en local, usando un nucleo compartido Kotlin/WebView/TWA para mantener el peso ligero y actualizaciones instantaneas.

---

## Fase 4 — Paquete Maestro Android ("Experiencia iPhone / iPad + Ecosistema LeoraOS")
**Objetivo:** Un instalador todo-en-uno que da a cualquier telefono o tablet Android la estetica pulida de iPhone/iPad (Liquid Glass + gestos + centro de control + dock translucido) pero con la **iconografia oficial de LeoraOS** y **todas las LeoraApps integradas y sincronizadas con tu LeoraPC**.

| # | Componente del Paquete Maestro | Funcion |
|---|---|---|
| 4.1 | **Pack Iconografico LeoraOS Mobile (`LeoraIconPack.apk` + `.zip`)** | Iconos vectoriales/PNG de todas las LeoraApps + mapeo de apps comunes de Android (Telefono, Mensajes, Camara, Galeria, Ajustes, Reloj, Navegador) con estilo Liquid Glass Flowers Gate. |
| 4.2 | **Preset Visual iPhone / iPad + Flowers Gate** | Configuracion lista para importar en **Lawnchair / Nova / Smart Launcher** + widgets de reloj/clima/bateria Liquid Glass + fondos Dia/Noche 9:16 y 16:10 + sonidos del sistema LeoraOS. |
| 4.3 | **Instalador 1-Clic desde LeoraPC por USB (`leora-android-suite-installer`)** | Conecta el movil/tablet por USB (`adb`) y en 1 clic instala todas las APKs de LeoraOS, copia fondos, iconos y sonidos, aplica el preset y empareja automaticamente Continuity con tu PC. |
| 4.4 | **Instalador Sin Cable (`LeoraOS-Android-Suite.apk` / Web QR)** | Asistente guiado en el propio Android para instalar las APKs del ecosistema y aplicar la personalizacion paso a paso sin necesitar cable USB. |

---

## Orden recomendado de ejecucion inmediata
1. **Arrancar Fase 1 ahora:** Generar el **repositorio APT propio** (`site/apt/`) + los **manifiestos de tiendas Linux** (Flathub/AppStream/AUR) + **guia/script de subida de la ISO a Google Drive** + **GitHub Actions** para publicar la web gratis en Cloudflare Pages / GitHub Pages.
2. **En cuanto subas la ISO a Google Drive:** Activar enlace directo + lanzar **Fase 2** (Kit de redes + Shorts de lanzamiento con `ShortsStudio`).
3. **Pasar a Fase 3 y Fase 4:** Configurar el compilador automatico de APKs (GitHub Actions / SDK local), empaquetar las APKs de todas las LeoraApps y crear el **Instalador Maestro Android estilo iPhone + LeoraOS**.
