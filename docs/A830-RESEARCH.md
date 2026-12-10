# Adreno 830 — investigación y decisiones técnicas

Fecha de revisión: 2026-12-10

## Estado del proyecto

El workflow anterior compiló correctamente Mesa 26.3.0-devel desde la rama Gen8 de whitebelyash y produjo un paquete Peanuts Native válido a nivel estructural. Ese resultado es una compilación, no una certificación de que el driver ya renderice correctamente en el POCO F7 Ultra.

Se conserva el flujo anterior como referencia del primer build. Se añade un segundo flujo basado en Mesa main, con una receta comunitaria A8xx más reciente y un commit explícito de Mesa.

## Hallazgos relevantes para Adreno 830

1. No activar 64 KiB de compute shared memory a ciegas. La documentación de Banners-Turnip registra que subir cs_shared_mem_size de 32 a 64 KiB provocó fallos en pruebas Vulkan de conformidad en Adreno 830. Por eso el flujo nuevo no ejecuta a8xx_shared_mem.py.
2. Mantener desactivado double threadsize en la pila Gen8 antigua. La misma investigación comunitaria documenta fallos en pruebas de subgroup/compute en A830 cuando esa opción queda activada. El flujo nuevo parte de Mesa main y no aplica esa modificación antigua sin comprobar que corresponda a la revisión actual.
3. Probar el ajuste de prefetch de A830 por separado. tune_a830.py desactiva has_fs_tex_prefetch para A830, siguiendo el TODO que se encuentra en la configuración de Mesa. Es una variante experimental y debe compararse con el build base.
4. Conservar el formato de Peanuts Native. El paquete final incluye vulkan.ad0xxx.so y meta.json; no se asume que cualquier ZIP AdrenoTools sea automáticamente intercambiable.
5. Verificar ELF y paquete antes de subirlo. El nuevo empaquetador comprueba arquitectura AArch64, símbolos Vulkan Android, segmentos ELF compatibles con páginas de 16 KiB, CRC del ZIP y campos del manifiesto.
6. No introducir overclock ni forzar parámetros de potencia. El rendimiento debe medirse con el control de energía normal del sistema. Un cambio de frecuencia o de límites térmicos no demuestra una mejora del driver.

## Fuentes de investigación

- Mesa Android build documentation: https://docs.mesa3d.org/android
- Android 16 KB page-size compatibility: https://developer.android.com/guide/practices/page-sizes
- NDK release notes: https://github.com/android/ndk/releases
- Banners-Turnip source and A8xx notes: https://github.com/The412Banner/Banners-Turnip/tree/A8xx
- A8xx build workflow: https://github.com/The412Banner/Banners-Turnip/blob/A8xx/.github/workflows/turnip_build_a8xx.yml
- A830 prefetch patch: https://github.com/The412Banner/Banners-Turnip/blob/A8xx/patches/tune_a830.py
- A8xx no-double-threadsize note: https://github.com/The412Banner/Banners-Turnip/blob/A8xx/patches/a8xx_no_double_threadsize.py
- Gen8 base source: https://github.com/whitebelyash/mesa-unified/tree/turnip/gen8

## Cómo comparar los dos builds

- Gen8 legacy: Mesa 26.3.0-devel, base Gen8 9c7e022677dfa3abb356c2b6732cbd2e25783d01, 93 cherry-picks de la receta Peanuts Native fijada.
- Mesa main A830: Mesa commit fijado en el workflow, receta Banners-Turnip fijada, parche A830 de prefetch activado.

Prueba ambos con la misma versión del emulador, juego, resolución, ajustes, temperatura inicial y escena. Registra FPS medio, 1% low si está disponible, stutter, artefactos, cierres y temperatura. No declares ganador por una sola escena ni por el FPS máximo.

## Limitaciones conocidas

- CI no puede comprobar la carga real en el POCO F7 Ultra.
- El driver todavía necesita pruebas en el dispositivo con logs de Vulkan/AdrenoTools.
- El ajuste A830 de prefetch debe revertirse si causa regresiones.
- El paquete solo debe instalarse mediante el cargador de drivers de la aplicación compatible; no reemplaces bibliotecas Vulkan del sistema.
