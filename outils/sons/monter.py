#!/usr/bin/env python3
"""Montage des bruitages Sonniss de GOTHA.

Usage, depuis le dépôt :  python3 -I outils/sons/monter.py <dossier extrait de GOTHA-Sonniss.zip> [jeu/sons]

Lit affectations.json, vérifie l'empreinte SHA-256 de chaque WAV (les originaux ne sont jamais modifiés),
puis, pour chaque piste : conversion en 48 kHz (afconvert, macOS), choix du passage, suppression du silence
de tête, fondus, harmonisation du niveau par catégorie, et encodage AAC (.m4a), lisible par les navigateurs
mobiles et de bureau. Une piste partagée par deux événements ne produit qu'un seul fichier.
Écrit aussi sons.json : durée, niveau et crête de chaque fichier produit.
"""
import array, hashlib, json, math, os, struct, subprocess, sys, tempfile

# piste -> (nom du fichier produit, début du passage en s, durée en s, fondu de sortie en s, catégorie)
# Durées calées sur les animations à la vitesse ×1 : orbe 0,42 s, charge 0,62 s (contact vers 0,45 s),
# arrivée 0,48 s, départ 0,52 s, renvoi 0,46 s, impulsion 0,42 s.
COUPES = {
    '03': ('03-pioche',        0.03, 0.32, 0.12, 'discret'),   # pioche et renvoi en main : premier glissé de carte
    '05': ('05-carte',         0.00, 0.17, 0.05, 'discret'),   # carte jouée : le fichier entier
    '27': ('27-declenchement', 0.10, 0.55, 0.25, 'discret'),   # déclenchement : le claquement du couvercle
    '18': ('18-degats',        0.00, 0.42, 0.18, 'ordinaire'),
    '02': ('02-affaiblissement', 0.03, 0.60, 0.25, 'ordinaire'),
    '04': ('04-dementi',       0.00, 0.70, 0.30, 'ordinaire'),
    '17': ('17-soin',          0.00, 0.90, 0.40, 'ordinaire'),
    '19': ('19-rachat',        0.03, 0.80, 0.35, 'ordinaire'),
    '20': ('20-influence',     0.03, 0.95, 0.40, 'ordinaire'),
    '08': ('08-depart',        0.00, 0.85, 0.40, 'ordinaire'),  # départ et nouvel attribut
    '09': ('09-arrivee',       0.03, 0.75, 0.30, 'ordinaire'),
    '28': ('28-attaque',       0.05, 0.80, 0.30, 'ordinaire'),  # la crête tombe au contact de la charge
    '36': ('36-pouvoir',       0.00, 1.20, 0.55, 'spectaculaire'),
    '37': ('37-recours',       0.15, 0.95, 0.45, 'spectaculaire'),
    '12': ('12-immunite',      0.03, 1.20, 0.60, 'spectaculaire'),
    '34': ('34-gel',           0.00, 1.05, 0.45, 'spectaculaire'),
    '32': ('32-transformation', 0.08, 1.15, 0.50, 'spectaculaire'),
    '15': ('15-broyeuse',      0.05, 1.10, 0.50, 'spectaculaire'),
}
# niveau efficace visé (dBFS, mesuré sur la partie audible) : les sons fréquents restent en retrait
CIBLE = {'discret': -25.0, 'ordinaire': -21.0, 'spectaculaire': -18.5}
CRETE_MAX = -1.5  # marge pour le léger dépassement de crête de l’encodage AAC
FONDU_ENTREE = 0.004

def read_wav_f32(p):
    b = open(p, 'rb').read(); i = 12; fmt = data = None
    while i < len(b):
        cid = b[i:i+4]; sz = struct.unpack('<I', b[i+4:i+8])[0]
        if cid == b'fmt ': fmt = struct.unpack('<HHIIHH', b[i+8:i+24])
        if cid == b'data': data = b[i+8:i+8+sz]
        i += 8 + sz + (sz & 1)
    a = array.array('f'); a.frombytes(data); ch = fmt[1]
    return [list(a[c::ch]) for c in range(ch)], fmt[2]

def write_wav_f32(p, chans, sr):
    n = len(chans[0]); ch = len(chans); a = array.array('f', [0.0]) * (n * ch)
    for c in range(ch): a[c::ch] = array.array('f', chans[c])
    data = a.tobytes()
    with open(p, 'wb') as f:
        f.write(b'RIFF' + struct.pack('<I', 4 + 26 + 12 + 8 + len(data)) + b'WAVE')
        f.write(b'fmt ' + struct.pack('<IHHIIHHH', 18, 3, ch, sr, sr * ch * 4, ch * 4, 32, 0))
        f.write(b'fact' + struct.pack('<II', 4, n))
        f.write(b'data' + struct.pack('<I', len(data)) + data)

def db(x): return 20 * math.log10(max(x, 1e-9))

def niveau(chans, sr):
    """RMS des fenêtres de 10 ms audibles (à moins de 40 dB de la plus forte) et crête."""
    w = max(1, sr // 100); n = len(chans[0]); rms = []
    for s in range(0, n, w):
        e = min(n, s + w); acc = sum(c[j] * c[j] for c in chans for j in range(s, e))
        rms.append(math.sqrt(acc / (len(chans) * (e - s))))
    top = max(rms); act = [r for r in rms if r > top * 0.01]
    return db(math.sqrt(sum(r * r for r in act) / len(act))), db(max(abs(x) for c in chans for x in c))

def monter(chans, sr, debut, duree, fondu, cat):
    n = len(chans[0]); s0 = int(debut * sr)
    # silence de tête : premier échantillon à moins de 45 dB de la crête du fichier, avec 3 ms d'avance
    pk = max(abs(x) for c in chans for x in c); seuil = pk * 10 ** (-45 / 20)
    k = s0
    while k < n and all(abs(c[k]) < seuil for c in chans): k += 1
    s0 = max(s0, k - int(0.003 * sr)); s1 = min(n, s0 + int(duree * sr))
    out = [c[s0:s1] for c in chans]; m = len(out[0])
    fi, fo = int(FONDU_ENTREE * sr), int(min(fondu, duree) * sr)
    for c in out:
        for j in range(min(fi, m)): c[j] *= j / fi
        for j in range(min(fo, m)):  # fondu en cosinus, sans coupure
            c[m - 1 - j] *= 0.5 - 0.5 * math.cos(math.pi * j / fo)
    lv, cr = niveau(out, sr)
    g = 10 ** ((CIBLE[cat] - lv) / 20)
    if cr + db(g) > CRETE_MAX: g = 10 ** ((CRETE_MAX - cr) / 20)
    out = [[x * g for x in c] for c in out]
    lv, cr = niveau(out, sr)
    return out, m / sr, lv, cr

def main():
    src = sys.argv[1]; dst = sys.argv[2] if len(sys.argv) > 2 else 'jeu/sons'
    aff = json.load(open(os.path.join(src, 'affectations.json'), encoding='utf-8'))
    pistes = {}
    for k, v in aff.items():
        if v.get('decision') != 'Sonniss': continue
        p = os.path.join(src, v['fichier'])
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        if h != v['sha256']: sys.exit(f'Empreinte différente pour {v["fichier"]}')
        pistes.setdefault(v['piste'], {'fichier': p, 'evenements': []})['evenements'].append(k)
    os.makedirs(dst, exist_ok=True); bilan = {}
    with tempfile.TemporaryDirectory() as tmp:
        for piste, info in sorted(pistes.items()):
            nom, debut, duree, fondu, cat = COUPES[piste]
            f48 = os.path.join(tmp, piste + '.wav'); subprocess.run(['afconvert', '-f', 'WAVE', '-d', 'LEF32@48000', '--src-complexity', 'bats', '-r', '127', info['fichier'], f48], check=True)
            chans, sr = read_wav_f32(f48)
            out, d, lv, cr = monter(chans, sr, debut, duree, fondu, cat)
            fw = os.path.join(tmp, nom + '.wav'); write_wav_f32(fw, out, sr)
            fm = os.path.join(dst, nom + '.m4a')
            subprocess.run(['afconvert', '-f', 'm4af', '-d', 'aac', '-b', '96000', '-q', '127', fw, fm], check=True)
            bilan[nom] = {'piste': piste, 'evenements': info['evenements'], 'categorie': cat, 'debut': debut, 'duree': round(d, 3),
                          'niveau_dB': round(lv, 1), 'crete_dB': round(cr, 1), 'octets': os.path.getsize(fm),
                          'original': os.path.basename(info['fichier']), 'duree_originale': round(len(chans[0]) / sr, 3)}
            print(f"{piste} {nom:20s} {','.join(info['evenements']):14s} {d:4.2f} s  {lv:6.1f} dB  crête {cr:5.1f} dB  {os.path.getsize(fm) // 1024} Ko")
    json.dump(bilan, open(os.path.join(dst, 'sons.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
