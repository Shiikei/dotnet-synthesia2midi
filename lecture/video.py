# video.py (2026-12-24, v3.0.1) : lecture de la video par ffmpeg, commune a tous les scripts
#   - image de travail : 1280 px de large. Une video deja en 1280 est lue telle quelle (memes notes qu'avant) ; les autres sont mises a l'echelle partout,
#     vitesse comprise : px/image, reperes et contact sont donc toujours dans la meme image.
#   - une lecture arretee en route donne une erreur (code 1), jamais un resultat partiel.
import sys, json, subprocess, functools
LARGE = 1280
def infos(F, champs, flux='v:0'):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', flux, '-show_entries', 'stream=' + champs, '-of', 'json', F], capture_output=True, text=True)
    if r.returncode: sys.exit('video illisible : ' + r.stderr.strip()[-200:])
    return json.loads(r.stdout).get('streams') or []
@functools.lru_cache(None)
def travail(F):                      # hauteur de l'image de travail, et debut de filtre ffmpeg qui la produit
    s = infos(F, 'width,height')
    if not s: sys.exit('aucune image dans ce fichier')
    w, h = s[0]['width'], s[0]['height']
    return (h, '') if w == LARGE else (int(round(h * LARGE / w / 2) * 2), 'scale=%d:-2,' % LARGE)
def fini(p, quoi):                   # a appeler quand ffmpeg n'envoie plus rien : fin normale, ou lecture interrompue ?
    c = p.wait()
    if c: sys.exit('lecture de la video interrompue (%s, ffmpeg code %d)' % (quoi, c))
def lire(cmd, quoi):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode: sys.exit('lecture de la video interrompue (%s, ffmpeg code %d) %s' % (quoi, r.returncode, r.stderr.decode(errors='replace').strip()[-200:]))
    return r.stdout
def complete(F, n):                  # n images decodees, contre le nombre annonce par le fichier (mp4) : un fichier tronque peut finir sans erreur
    s = infos(F, 'nb_frames'); a = s[0].get('nb_frames', '') if s else ''
    if a.isdigit() and n < .98 * int(a): sys.exit('video incomplete : %d images lues sur %s' % (n, a))
