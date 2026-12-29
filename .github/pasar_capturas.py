"""Copia solo imágenes PNG auténticas con nombres conocidos. Lo demás se queda fuera.   Uso: python pasar_capturas.py recibido limpio"""
import re, struct, sys, zlib
from pathlib import Path
de, a = Path(sys.argv[1]), Path(sys.argv[2]); a.mkdir()   # falla si la carpeta ya existe: debe ser nueva
NOMBRE = re.compile(r'(?:iPhone-|iPad-)?[a-z0-9][a-z0-9-]{0,60}\.png')
def imagen(b):
    """Vuelve a armar el PNG solo con lo que se dibuja: medidas, colores y pixeles. None si algo no cuadra."""
    if b[:8] != b'\x89PNG\r\n\x1a\n': return None
    sale, i = b[:8], 8
    while i + 12 <= len(b):
        n, tipo = struct.unpack('>I4s', b[i:i + 8]); trozo = b[i:i + 12 + n]
        if len(trozo) != 12 + n or struct.unpack('>I', trozo[-4:])[0] != zlib.crc32(trozo[4:-4]) or (i == 8) != (tipo == b'IHDR'): return None
        if tipo in (b'IHDR', b'PLTE', b'IDAT', b'IEND', b'tRNS', b'sRGB', b'gAMA'): sale += trozo
        i += 12 + n
        if tipo == b'IEND': return sale
    return None
van, fuera = 0, []
for grupo in ('android', 'iphone'):
    for f in sorted((de / grupo).rglob('*')) if (de / grupo).is_dir() else []:
        if f.is_symlink() or f.is_dir(): fuera += [f.name] if f.is_symlink() else []; continue
        b = imagen(f.read_bytes()) if f.parent == de / grupo and NOMBRE.fullmatch(f.name) and f.stat().st_size < 20_000_000 else None
        if b is None or van >= 60: fuera.append(f.name); continue
        (a / grupo).mkdir(exist_ok=True); (a / grupo / f.name).write_bytes(b); van += 1
print(f'{van} capturas; fuera: {len(fuera)}', [x.encode('ascii', 'replace').decode()[:60] for x in fuera[:10]]); sys.exit(van == 0)
