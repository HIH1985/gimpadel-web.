# Del CAD de GIMPADEL al configurador 3D

Convierte un OBJ exportado del CAD (milímetros, Z arriba) en un GLB ligero para la web.

1. `python3 split.py Pista.obj carpeta/`: clasifica las piezas por su nombre.
   - Tornillería (tornillos, tuercas, arandelas, conos, calzos y tapones): se elimina.
   - Mallas electrosoldadas: se sustituyen por paneles con textura y se guardan en `panels.json`.
   - Vidrios, chapas de logo, báculos y estructura: se separan en un OBJ por material.

   El script también pasa a metros y centra la pista según la posición de los vidrios. Si el modelo es otro, hay que revisar `CX` y `CY`.
2. Pasar cada OBJ a GLB con `obj2gltf -i steel.obj -o steel.glb --binary` (y lo mismo con glass, logo y light).
3. Unirlos: `gltf-transform merge steel.glb glass.glb logo.glb light.glb court.glb --merge-scenes`.
4. `node optim.mjs court.glb panels.json berilio-xxx.glb 0.00015`: suelda, simplifica con un error máximo de unos 3 mm, comprime con meshopt e incluye los paneles.
5. Copiar el GLB a `web/assets/models/` y generar la copia `.glb.js` en base64, que es la que usa la vista previa con doble clic.

Resultado con la Berilio Full Panoramic V5: el OBJ de 81 MB y 1,9 millones de caras queda en un GLB de 240 KB con unas 89.000 caras.

## Berilio Pro (OBJ exportado desde FBX, sin nombres de pieza)

El OBJ `Berilio_PRO_4H.obj` (144 MB, 3,2 millones de caras) trae todo en un único grupo y solo 16 materiales, así que se clasifica por geometría:

1. `python3 views.py Pista.obj` guarda los vértices (`V.npy`, `M.npy`) y dibuja vistas por material para identificarlos (aquí el vidrio es el material 3).
2. `python3 comp.py Pista.obj` calcula las piezas conexas (necesita scipy).
3. `python3 split_pro.py`:
   - elimina las piezas de menos de 8 cm (tornillos, pinzas y grapas: unos 2,1 millones de caras);
   - detecta los alambres de 4 mm y agrupa cada malla en un panel;
   - separa los báculos por encima de 4,1 m;
   - centra la pista con `CX`/`CY` según los vidrios.
4. Seguir con los pasos 2 a 5 de arriba. Al optimizar se pasa también la posición de los báculos: `node optim.mjs court.glb panels.json berilio-pro.glb 0.00015 '{"lights":{"x":5.995,"z":5.07}}'`.

Resultado: un GLB de 351 KB con unas 135.000 caras y 30 paneles de malla.
