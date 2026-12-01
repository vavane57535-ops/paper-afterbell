# All the HD pictures of the film (overlays), drawn once. Avatars come from the characters' sprites (base30).
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
import hd
from hd import save, shadowed, system_line, chat_msg, command_box, member_counter, hud_panel, hud_reticle, red_frame, title_card, caption, RED, RED2

W8, GREY = (255, 255, 255), (219, 222, 225)
ROLEC = hd.ROLE_COL
AV = {}
def avatars():
    """round avatars cropped from each character's idle sprite (head + shoulders)"""
    try:
        sys.path.insert(0, '/home/claude/work/fight2')
        from geo import Geo
        g = Geo('/home/claude/work/film30/base30.srush')
        import base64, io
        for c in g.P['chars']:
            a = next((a for a in c['anims'] if a['name'].endswith(' idle')), None)
            if not a: continue
            sid = a['frames'][0]['sprite']
            sp = next(s for s in c['sprites'] if s['id'] == sid)
            src = g.P['images'][sp['img']]['src']
            im = Image.open(io.BytesIO(base64.b64decode(src.split(',', 1)[1]))).convert('RGBA')
            if c.get('facesLeft'): im = im.transpose(Image.FLIP_LEFT_RIGHT)
            h = im.height
            AV[c['name']] = im.crop((0, 0, im.width, int(h * 0.62)))
    except Exception as e:
        print('avatars skipped:', e)

def role_of(n):
    return {'Evan': 'proprio', 'Ink': 'fondateur', 'Hanane': 'membre', 'Ashura': 'staff', 'Luna': 'staff', 'Metallix': 'hacker'}.get(n, 'membre')

def main():
    avatars()
    # title & cards
    save(title_card('LE GRAND RAID', 'un film du serveur'), 'title')
    save(caption('#général — 21:47', size=64), 'cap_general')
    save(caption('salon archivé — #ancien-général', size=60), 'cap_archive')
    save(caption('il y a deux ans...', size=70, col=(255, 236, 200)), 'cap_flashback')
    save(caption('la cour', size=64), 'cap_cour')
    save(caption('corbeille du serveur', size=60, col=(200, 220, 255)), 'cap_corbeille')
    save(caption('le toit', size=64), 'cap_toit')
    save(caption('le lendemain', size=64), 'cap_lendemain')
    # opening HUD: servers deleted one after the other
    for i, (srv, n) in enumerate([('MINECRAFT RP FR', '3 412'), ('LES POTES DU LYCÉE', '58'), ('FORTNITE TEAM', '1 207'), ('ANIME FR', '9 870')]):
        save(hud_panel([(f'MEMBRES : {n}', None), ('STATUT : SUPPRIMÉ', W8)], title=f'SERVEUR « {srv} »', width=820, bar=1.0), f'hud_srv{i}')
    save(hud_panel([('MEMBRES : 1 024', None), ('PROPRIÉTAIRE : EVAN', W8), ('THÈME : RP ÉCOLE EN PAPIER', None)], title='NOUVELLE CIBLE', big='« FPE RP »', width=860, bar=0.05), 'hud_target')
    save(red_frame(text='INTRUSION'), 'hud_frame')
    save(hud_reticle(360, 'CIBLE VERROUILLÉE'), 'hud_reticle')
    # scan (S05)
    scans = [('EVAN', 'PROPRIÉTAIRE', 'ÉLEVÉE', 0.9), ('INK', 'FONDATEUR', 'ÉLEVÉE', 0.8), ('ASHURA', 'STAFF', 'MOYENNE', 0.55),
             ('LUNA', 'STAFF', 'MOYENNE', 0.5), ('ERZO', 'MEMBRE', 'NÉGLIGEABLE', 0.08), ('HANANE', 'MEMBRE', 'NÉGLIGEABLE', 0.06)]
    for n, r, t, b in scans:
        save(hud_panel([(f'RÔLE : {r}', None), (f'MENACE : {t}', W8)], title=f'SCAN : {n}', width=760, bar=b), f'scan_{n.lower()}')
    save(hud_panel([('RÔLE : MEMBRE', None), ('MERCI POUR LE LIEN.', W8)], title='SCAN : SASAKI', width=760, bar=0.02), 'scan_sasaki')
    save(hud_panel([('RÔLE : MEMBRE', None), ('MENACE : AUCUNE', W8), ('POIDS : EXCESSIF', W8)], title='SCAN : DARKY', width=760, bar=0.0), 'scan_darky')
    save(hud_panel([('DONNÉES : INTROUVABLES', W8), ('RÔLE : AUCUN', None)], title='SCAN : ERZO', big='ERREUR', width=760), 'scan_erzo_err')
    save(hud_panel([('DONNÉES : INTROUVABLES', W8), ('RÔLE : AUCUN', None)], title='SCAN : HANANE', big='ERREUR', width=760), 'scan_hanane_err')
    for k, (t, v) in enumerate([('DONNÉE COPIÉE', 'CHAOS SPEAR'), ('DONNÉE COPIÉE', 'FLAMMES'), ('DONNÉE COPIÉE', 'VITESSE DU PROPRIÉTAIRE'),
                                 ('DONNÉE COPIÉE', 'PSYCHOKINÉSIE'), ('DONNÉE COPIÉE', 'ÉLECTRICITÉ'), ('DONNÉE COPIÉE', 'ROQUETTES'),
                                 ('DONNÉE COPIÉE', 'BOULE DE DÉMOLITION')]):
        save(hud_panel([(v, W8)], title=t, width=700), f'copy_{k}')
    save(hud_panel([('7 / 7', W8), ('ARSENAL COMPLET', None)], title='DONNÉES COPIÉES', width=700, bar=1.0), 'copy_all')
    for who, role in [('INK', 'FONDATEUR'), ('ASHURA', 'STAFF'), ('LUNA', 'STAFF'), ('EVAN', 'PROPRIÉTAIRE')]:
        save(hud_panel([(f'CIBLE : {who}', W8)], title=f'RÔLE {role} : RETIRÉ', width=760), f'role_{who.lower()}')
    save(hud_panel([('ANCIEN : EVAN', None), ('NOUVEAU : METALLIX', W8)], title='TRANSFERT DE PROPRIÉTÉ', width=820), 'transfer_metallix')
    # Discord notifications
    def sysl(name, txt, kind, who=None):
        col = ROLEC[role_of(who or name)] if name else GREY
        return shadowed(system_line([(name, col, True), (txt, GREY, False)] if name else [(txt, GREY, False)], kind))
    for n in ['Kévin', 'Inès', 'Lucas', 'Noah', 'Jade', 'Yanis', 'Lina', 'Raven']:
        save(sysl(n, ' a été expulsé du serveur.' if n not in ('Inès', 'Jade', 'Lina') else ' a été expulsée du serveur.', 'kick'), f'kick_{n.lower().replace("é", "e").replace("è", "e")}')
    for n in ['Ink', 'Darky', 'Metallix']:
        save(sysl(n, ' a été banni du serveur.', 'ban'), f'ban_{n.lower()}')
    for n in ['Ink', 'Darky']:
        save(sysl(n, ' a été restauré depuis la corbeille.', 'restore'), f'restore_{n.lower()}')
    save(sysl('Hanane', ' a créé le serveur.', 'join'), 'flash_create')
    for n in ['Evan', 'Ink', 'Erzo', 'Ashura', 'Luna', 'Darky', 'Sasaki']:
        save(sysl(n, ' a rejoint le serveur.', 'join', who='membre'), f'join_{n.lower()}')
    save(sysl('', 'Transfert de propriété : Hanane → Evan', 'crown'), 'own_hanane_evan')
    save(sysl('', 'Transfert de propriété : Evan → Metallix', 'crown'), 'own_evan_metallix')
    save(sysl('', 'Transfert de propriété : Hanane → Evan', 'crown'), 'own_back_evan')
    save(sysl('Erzo', ' a reçu le rôle Staff.', 'role', who='Erzo'), 'role_erzo_staff')
    save(sysl('Sasaki', ' a cliqué sur un lien : nitro-gratuit-pas-du-tout-une-arnaque.biz', 'error'), 'link_sasaki')
    save(sysl('Sasaki', ' a reçu un message : « NITRO GRATUIT 2 LE RETOUR »', 'error'), 'link_sasaki2')
    save(sysl('Metallix', ' a reçu le rôle Administrateur.', 'role', who='Metallix'), 'role_metallix_admin')
    save(sysl('', 'Transfert de propriété : Metallix → Hanane', 'crown'), 'own_metallix_hanane')
    save(sysl('Ashura', ' a reçu le rôle Staff.', 'role', who='Ashura'), 'role_ashura_back')
    save(sysl('Luna', ' a reçu le rôle Staff.', 'role', who='Luna'), 'role_luna_back')
    save(sysl('Ink', ' a reçu le rôle Fondateur.', 'role', who='Ink'), 'role_ink_back')
    # Metallix deletes the channels (S13b)
    chans = ['# général', '# règles', '# annonces', '# memes']
    DEAD = (110, 110, 118)
    for k in range(4):
        gone = {3: k >= 1, 2: k >= 2, 1: k >= 3}
        rows = [((c + '   [SUPPRIMÉ]') if gone.get(i) else c, DEAD if gone.get(i) else (W8 if i == 0 else None)) for i, c in enumerate(chans)]
        save(hud_panel(rows, title='SALONS : FPE RP', width=640), f'del_{k}')
    # chat messages
    save(shadowed(chat_msg('Raven', "c'est pas moi je vous jure", 'membre', AV.get('Raven'))), 'msg_raven')
    save(shadowed(chat_msg('Metallix', 'bonsoir.', 'hacker', AV.get('Metallix'))), 'msg_metallix')
    save(shadowed(chat_msg('Metallix', '@everyone la cour. maintenant. venez tous.', 'hacker', AV.get('Metallix'))), 'msg_metallix_cour')
    # commands
    save(shadowed(command_box('/ban Metallix', 'Erreur : permission refusée.')), 'cmd_ban_fail')
    save(shadowed(command_box('/ban Metallix')), 'cmd_ban_typing')
    save(shadowed(command_box('/ban Metallix', 'Metallix a été banni du serveur.', ok=True)), 'cmd_ban_ok')
    # member counter
    for n in (1024, 612, 87, 9, 2, 1024):
        save(shadowed(member_counter(n)), f'count_{n}')
    print('hd done', len(os.listdir(hd.OUT)))

if __name__ == '__main__':
    main()
