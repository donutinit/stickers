# stickers

Stickers de WhatsApp en español mexicano, con humor irónico, grosero y de memes. El [README](README.md#regenerarlos) tiene las recetas, scripts y estilos.

## Edición y revisión

- Si piden otro estilo, agrega una variante y conserva la anterior. Si piden cambiar una sola cosa, deja intacto todo lo demás.
- No tapes la cara. Usa letra grande, con contorno o halo cuando haga falta, y divide frases largas en dos o tres renglones.
- Revisa cada sticker a tamaño real en una hoja de contacto sobre claro `#efeae2` y oscuro `#0b141a`. En animados, revisa varios cuadros.
- Puedes usar imágenes que no tengan licencia libre. Acredita toda imagen, foto, emoji y fuente nueva en [CREDITS.md](CREDITS.md) con su URL, autor y licencia, o «por confirmar» si no se conocen. Solo versiona fuentes libres; Impact se instala aparte.

## Formato y publicación

- WebP de 512 × 512 px. Fijos de menos de 100 KB; animados de menos de 500 KB y hasta 10 s. No mezcles fijos y animados en un paquete. Cada paquete lleva un `tray.png` de 96 × 96 px.
- Codifica los animados con `src/encode.sh` para que los cuadros completos no dejen líneas negras.
- Todo sticker final va en `packs/`. Si agregas, quitas o renombras un `.webp`, regenera la galería con `python3 src/gallery.py` y verifica con `python3 src/gallery.py --check` desde la raíz. No edites la galería a mano.
- Cada sticker nuevo va con commit corto en español y push. Las pruebas por WhatsApp siguen la skill `wacli`.
