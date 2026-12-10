import pygame
from PIL import Image, ImageSequence

pygame.init()
#### Paramètres liés à la fenêtre ####
largeur, hauteur = 850, 600
ecran = pygame.display.set_mode((largeur, hauteur))
pygame.display.set_caption("Combat - Pokémon tour par tour")

DUREE_FRAME = 130  # duree d'affichage (en ms) d'une frame d'animation avant de passer a la suivante
police = pygame.font.SysFont("Poppins", 32)
COULEUR_TEXTE = (255, 255, 255)
COULEUR_PV = (255, 0, 0)
COULEUR_BARRE_HAUTE = (0, 255, 0)
COULEUR_BARRE_MOYENNE = (255, 165, 0)
COULEUR_BARRE_BASSE = (255, 0, 0)
COULEUR_BOUTON = (0, 0, 255)
COULEUR_BOUTON_SURVOL = (80, 80, 255)
COULEUR_MENU = (0, 0, 255)
COULEUR_SELECTION = (255, 200, 0)
LARGEUR_BARRE_MAX = 100
HAUTEUR_BARRE = 20

# Noms de vos images d'arènes (sans le .jpg), dans le dossier images/arenes/
arenes = ["planete-jupiter-2", "spaceship", "arene boxe", "jungle", "japon"]

def charger_feuille_sprites(chemin_fichier, nombre_frames, taille):
    """
    Découpe une feuille de sprites (une image contenant plusieurs frames
    alignées horizontalement) en une liste d'images séparées, redimensionnées
    à la taille donnée.

    Paramètres :
    -----------
        chemin_fichier (str) : chemin du fichier image (par exemple
            "images/perso1/idle.png").
        nombre_frames (int) : nombre de frames alignées horizontalement dans
            le fichier.
        taille (tuple) : (largeur, hauteur) à laquelle redimensionner chaque frame.

    Retourne :
    -------
        Une liste d'images Pygame (Surface), une par frame, dans l'ordre.
    """
    feuille = pygame.image.load(chemin_fichier).convert_alpha()
    largeur_frame = feuille.get_width() // nombre_frames
    hauteur_frame = feuille.get_height()
    images = []
    for i in range(nombre_frames):
        zone = pygame.Rect(i * largeur_frame, 0, largeur_frame, hauteur_frame)
        frame = feuille.subsurface(zone).copy()
        frame = pygame.transform.scale(frame, taille)
        images.append(frame)
    return images

def couleur_barre_vie(pourcentage_pv):
    """
    Choisit la couleur de la barre de vie en fonction du pourcentage de PV
    restants, pour prévenir visuellement le joueur quand un personnage est en
    danger.

    Paramètres :
    -----------
        pourcentage_pv (float) : proportion de PV restants, entre 0 et 1
            (par exemple 0.8 pour 80% des PV).

    Retourne :
    -------
        Un tuple de couleur RGB : COULEUR_BARRE_HAUTE si pourcentage_pv > 0.5,
        COULEUR_BARRE_MOYENNE si pourcentage_pv > 0.2, COULEUR_BARRE_BASSE sinon.
    """
    if pourcentage_pv > 0.5:
        return COULEUR_BARRE_HAUTE
    if pourcentage_pv > 0.2:
        return COULEUR_BARRE_MOYENNE
    else:
        return COULEUR_BARRE_BASSE

def dessiner_barre_vie(ecran, personnage, x, y):
    """
    Dessine à l'écran, à la position (x, y), le nom, les PV (en texte) et la
    barre de vie colorée (verte/orange/rouge selon les PV restants) d'un
    personnage. Vous n'avez pas besoin de comprendre le détail de cette
    fonction, il vous suffira de l'appeler avec un personnage et une position.
    """
    texte_nom = police.render(personnage.get("nom"), True, COULEUR_TEXTE)
    ecran.blit(texte_nom, (x, y))
    texte_pv = police.render(str(personnage.get("pv_courant")) + "/" + str(personnage.get("pv_initial")), True, COULEUR_PV)
    ecran.blit(texte_pv, (x, y + 25))
    pourcentage_pv = personnage.get("pv_courant") / personnage.get("pv_initial")
    largeur_actuelle = pourcentage_pv * LARGEUR_BARRE_MAX
    pygame.draw.rect(ecran, couleur_barre_vie(pourcentage_pv), (x, y + 50, largeur_actuelle, HAUTEUR_BARRE))


def nombre_total_frames(frames_par_action: dict):
    """
    Calcule le nombre total de frames (toutes actions confondues) d'un
    personnage, à partir de son dictionnaire de frames par action.

    Paramètres :
    -----------
        frames_par_action (dict) : nombre de frames pour chaque action, par
            exemple {"idle": 4, "marche": 6, "attaque": 3}.

    Retourne :
    -------
        Le nombre total de frames (int), en additionnant les valeurs du
        dictionnaire.
    """
    result = 0
    for i in frames_par_action.values():
        result += i
    return result

def charger_arene(chemin_fichier):
    """
    Charge une image de fond d'arène et la redimensionne à la taille de la
    fenêtre de jeu.

    Paramètres :
    -----------
        chemin_fichier (str) : chemin du fichier image de l'arène (par
            exemple "images/arenes/ciel.jpg").

    Retourne :
    -------
        L'image Pygame (Surface), redimensionnée à (largeur, hauteur).
    """
    image = pygame.image.load(chemin_fichier).convert()
    return pygame.transform.scale(image, (largeur, hauteur))

def charger_gif(chemin_fichier, taille):
    frames = []
    durees = []
    with Image.open(chemin_fichier) as gif:
        for frame in ImageSequence.Iterator(gif):
            image = frame.convert("RGBA")
            surface = pygame.image.fromstring(image.tobytes(), image.size, "RGBA")
            facteur = max(taille[0] / image.width, taille[1] / image.height)
            taille_image = (round(image.width * facteur), round(image.height * facteur))
            surface = pygame.transform.smoothscale(surface, taille_image)
            fond = pygame.Surface(taille, pygame.SRCALPHA)
            fond.blit(surface, ((taille[0] - taille_image[0]) // 2, (taille[1] - taille_image[1]) // 2))
            frames.append(fond)
            durees.append(max(10, frame.info.get("duration", 100)))
    return frames, durees

def survol_bouton(rect):
    """
    Indique si la souris est actuellement au-dessus d'un rectangle (utile pour
    donner un retour visuel avant même le clic).

    Paramètres :
    -----------
        rect (pygame.Rect) : le rectangle à tester (par exemple un bouton).

    Retourne :
    -------
        True si la position actuelle de la souris (pygame.mouse.get_pos())
        est à l'intérieur de rect, False sinon.
    """
    x, y = pygame.mouse.get_pos()
    return rect.collidepoint(x, y)

def dessiner_tour(ecran, personnage_actif):
    """
    Affiche en haut de l'écran un texte indiquant à qui c'est le tour de
    jouer.

    Paramètres :
    -----------
        ecran (Surface) : la fenêtre du jeu.
        personnage_actif (Personnage) : le personnage dont c'est le tour.

    Ne retourne rien, mais doit afficher (avec police.render puis ecran.blit)
    un texte du style "C'est à <nom> de jouer !" en haut de l'écran.
    """
    texte = police.render(f"C'est à {personnage_actif.get('nom')} de jouer !", True, COULEUR_TEXTE)
    ecran.blit(texte, (largeur // 2 - 150, 20))

class Personnage:
    def __init__(self, nom, position, dossier_images, frames_par_action, taille_sprite, pv_initial, force):
        """
        Crée un nouveau personnage.

        Paramètres :
        -----------
            nom (str) : le nom du personnage.
            position (tuple) : (x, y) position à l'écran (fixe, le personnage
                ne se déplace pas).
            dossier_images (str) : dossier contenant un fichier par action
                (idle.png, marche.png, attaque.png), chacun une feuille de sprites.
            frames_par_action (dict) : nombre de frames pour chaque action, par
                exemple {"idle": 4, "marche": 6, "attaque": 3}.
            taille_sprite (tuple) : (largeur, hauteur) à laquelle redimensionner les sprites.
            pv_initial (int) : les points de vie de départ (aussi les PV maximum).
            force (int) : la force de frappe du personnage.

        Ne retourne rien, mais doit initialiser :
        - nom, position, pv_initial, pv_courant (ils sont égaux aux pv_initial au départ), force ;
        - en_defense (booléen, False au départ) ;
        - action_courante (= "idle" au départ) ;
        - frame_index (= 0 au départ).

        Les deux lignes ci-dessous vous sont données : elles chargent les
        sprites dans frames et démarrent le chronomètre d'animation
        dernier_changement. À vous d'ajouter le reste.
        """
        self.frames = {}
        for action in ["idle", "marche", "attaque", "hurt"]:
            self.frames[action] = charger_feuille_sprites(
                dossier_images + "/" + action + ".bmp",
                frames_par_action[action], taille_sprite)
        self.dernier_changement = pygame.time.get_ticks()

        # Définitions
        self.nom: str = nom
        self.position: tuple[int] = position
        self.pv_initial = pv_initial
        self.force : int= force
        self.en_defense: bool = False
        self.pv_courant = pv_initial
        self.action_courante = "idle"
        self.frame_index = 0

    # accesseurs
    def get(self, value: str):
        return getattr(self, value)
    
    def set(self, content_to_modify: str, value:str):
        setattr(self, content_to_modify, value)

    def animer(self):
        """
        Met à jour l'animation du personnage : passe à l'image suivante de
        l'action en cours quand assez de temps s'est écoulé depuis le dernier
        changement d'image (voir DUREE_FRAME).

        Ne prend pas de paramètre (à part self) et ne retourne rien. Il y a
        deux cas possibles :
        - si moins de DUREE_FRAME millisecondes se sont écoulées depuis
          self.dernier_changement : il n'y a rien à faire, on garde la même
          image ;
        - sinon : on passe à l'image suivante (self.frame_index augmente de 1)
          et on remet self.dernier_changement à l'heure actuelle
          (pygame.time.get_ticks()) pour relancer le chronomètre. Si on arrive
          à la fin de la liste d'images de l'action en cours (self.frame_index
          est alors égal à la longueur de self.frames[self.action_courante]),
          on revient à l'image 0 et on remet aussi self.action_courante à
          "idle" : ainsi une animation ponctuelle comme "attaque" s'arrête
          toute seule une fois jouée, au lieu de se répéter à l'infini.
        """
        actuel = pygame.time.get_ticks()
        if actuel - self.dernier_changement >= DUREE_FRAME:
            self.dernier_changement = actuel
            self.frame_index += 1
            if self.frame_index >= len(self.frames[self.action_courante]):
                self.frame_index = 0
                self.action_courante = "idle"

    def frappe(self, adversaire):
        """
        Fait attaquer ce personnage sur un adversaire : déclenche l'animation
        d'attaque de ce personnage, puis réduit les PV courants de l'adversaire
        de la force de ce personnage, sans jamais descendre en dessous de 0.
        Utilisez les accesseurs de l'adversaire (get_pv_courant/set_pv_courant)
        plutôt que d'accéder directement à ses attributs, pour respecter
        l'encapsulation. Vous pouvez aussi changer adversaire.action_courante
        et adversaire.frame_index, par exemple pour lui donner une animation
        de personnage touché (si vous avez une action dédiée dans ses frames).

        Paramètres :
        -----------
            adversaire (Personnage) : le personnage qui reçoit le coup.

        Ne retourne rien.
        """
        self.frame_index = 0
        self.action_courante = "attaque"

        adversaire.set("frame_index", 0)
        adversaire.set("action_courante", "hurt")
        if adversaire.get("en_defense") == True:
            adversaire.set("pv_courant", (max(adversaire.get("pv_courant") - self.force//2, 0))) # enlève les PV de l'adversaire, mais pas en dessous de 0
            adversaire.set("en_defense", False)
        else:
            adversaire.set("pv_courant", (max(adversaire.get("pv_courant") - self.force, 0))) # enlève les PV de l'adversaire, mais pas en dessous de 0
    
    def se_defendre(self):
        """
        Fait passer ce personnage en position de défense : le prochain coup
        qu'il recevra sera réduit de moitié.

        Ne prend pas de paramètre (à part self) et ne retourne rien, mais doit
        mettre à jour self.en_defense.
        """

        '''adversaire.set("frame_index", 0)
        adversaire.set("action_courante", "attaque")'''

        self.frame_index = 0
        self.en_defense = True


def jouer_tour(personnage_actif, personnage_adverse, action):
    """
    Exécute l'action choisie par le joueur actif pendant son tour.

    Paramètres :
    -----------
        personnage_actif (Personnage) : le personnage dont c'est le tour.
        personnage_adverse (Personnage) : l'autre personnage.
        action (str) : l'action choisie, "Attaquer" ou "Se defendre".

    Ne retourne rien, mais doit : si action vaut "Attaquer", faire attaquer
    personnage_actif sur personnage_adverse (méthode frappe) ; si action vaut
    "Se defendre", faire passer personnage_actif en défense (méthode
    se_defendre).
    """
    if action == "Attaquer":
        personnage_actif.frappe(personnage_adverse)
    elif action == "Se defendre":
        personnage_actif.se_defendre()


def creer_bouton_texte(texte, largeur=160, hauteur=40):
    """
    Crée un bouton sous forme d'image (Surface Pygame) à partir d'un simple
    texte, pour l'utiliser dans un MenuBoutons. Vous n'avez pas besoin de
    comprendre le détail de cette fonction.
    """
    image = pygame.Surface((largeur, hauteur))
    image.fill(COULEUR_MENU)
    texte_rendu = police.render(texte, True, COULEUR_TEXTE)
    image.blit(texte_rendu, (largeur // 2 - texte_rendu.get_width() // 2,
                              hauteur // 2 - texte_rendu.get_height() // 2))
    return image


class MenuBoutons:
    # Classe fournie telle quelle : vous n'avez pas besoin de la modifier ni de
    # comprendre chaque ligne, seulement de savoir l'utiliser (voir plus bas).
    def __init__(self, x, y, boutons, espacement=10):
        self.x = x
        self.y = y
        self.espacement = espacement
        self.images = []
        self.valeurs = []
        for valeur, visuel in boutons:
            if isinstance(visuel, str):
                image = creer_bouton_texte(visuel)
            else:
                image = visuel
            self.images.append(image)
            self.valeurs.append(valeur)
        self.selection = None

    def rects(self):
        rects = []
        decalage = self.x
        for image in self.images:
            rects.append(pygame.Rect(decalage, self.y, image.get_width(), image.get_height()))
            decalage += image.get_width() + self.espacement
        return rects

    def afficher(self, ecran):
        for valeur, image, rect in zip(self.valeurs, self.images, self.rects()):
            ecran.blit(image, rect)
            if valeur == self.selection:
                pygame.draw.rect(ecran, COULEUR_SELECTION, rect, 4)
            if rect.collidepoint(pygame.mouse.get_pos()):
                pygame.draw.rect(ecran, COULEUR_BOUTON_SURVOL, rect, 4)

    def gerer_clic(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for valeur, rect in zip(self.valeurs, self.rects()):
                if rect.collidepoint(event.pos):
                    self.selection = valeur

def ecran_fin(gagnant):
    """
    Affiche l'écran de fin de partie : annonce le nom du gagnant et propose un
    bouton "Rejouer" qui relance l'écran d'accueil. Vous n'avez pas besoin de
    comprendre le détail de cette fonction, il vous suffira de l'appeler avec
    le personnage gagnant.
    """
    bouton_rejouer = pygame.Rect(largeur // 2 - 100, hauteur // 2 + 20, 200, 50)

    frames_fond, durees_frames = charger_gif("images/rickroll-roll.gif", (largeur, hauteur))
    indice_frame = 0
    temps_frame = 0
    horloge = pygame.time.Clock()
    voile = pygame.Surface((largeur, hauteur), pygame.SRCALPHA)
    voile.fill((0, 0, 0, 110))
    
    # réinitialisation
    perso1.set("pv_courant", perso1.get("pv_initial"))
    perso2.set("pv_courant", perso2.get("pv_initial"))
    perso1.set("action_courante", "idle")
    perso2.set("action_courante", "idle")

    continuer = True
    while continuer:
        temps_frame += horloge.tick(60)
        while temps_frame >= durees_frames[indice_frame]:
            temps_frame -= durees_frames[indice_frame]
            indice_frame = (indice_frame + 1) % len(frames_fond)

        ecran.blit(frames_fond[indice_frame], (0, 0))
        ecran.blit(voile, (0, 0))
        texte_gagnant = police.render(gagnant.get("nom") + " gagne !", True, COULEUR_TEXTE)
        ecran.blit(texte_gagnant, (largeur // 2 - 100, hauteur // 2 - 50))
        pygame.draw.rect(ecran, COULEUR_BOUTON_SURVOL if survol_bouton(bouton_rejouer) else COULEUR_BOUTON, bouton_rejouer)
        texte_bouton = police.render("Rejouer", True, COULEUR_TEXTE)
        ecran.blit(texte_bouton, (bouton_rejouer.x + 40, bouton_rejouer.y + 15))

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                continuer = False
            if event.type == pygame.MOUSEBUTTONDOWN and bouton_rejouer.collidepoint(event.pos):
                    return ecran_accueil()

        pygame.display.flip()

def jeu(arene):
    '''FRAMES_PERSO1: dict[str, int] = {"idle": 10, "marche": 16, "attaque": 7, "hurt" : 4}
    perso1 = Personnage("Lithia la Féroce", (100, 300), "images/perso1/Sprites", FRAMES_PERSO1, (150, 150), 250, 20)
    FRAMES_PERSO2: dict[str, int] = {"idle": 10, "marche": 16, "attaque": 7, "hurt": 4}
    perso2 = Personnage("Darian la Lame d'Acier", (600, 300), "images/perso1/Sprites", FRAMES_PERSO2, (150, 150), 250, 25)
''' # car déjà définis dans if __name__ == "__main__" #parce que déjà fait dans __name__ == "__main__"

    menu = MenuBoutons(325, 450, [("Attaquer", "Attaquer"), ("Se defendre", "Se defendre")])
    joueurs = [perso1, perso2]
    tour_actuel = 0

    continuer = True
    while continuer:
        joueur_actif = joueurs[tour_actuel]
        joueur_adverse = joueurs[1 - tour_actuel]
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                continuer = False
            
            menu.gerer_clic(event)
            if menu.selection is not None:
                jouer_tour(joueur_actif, joueur_adverse, menu.selection)
                tour_actuel = 1 - tour_actuel
                menu.selection = None
                
        fond = charger_arene("images/arenes/" + arene + ".jpg")
        
        ecran.blit(fond, (0, 0))
        perso1.animer()
        image_actuelle = perso1.frames[perso1.action_courante][perso1.frame_index]
        ecran.blit(image_actuelle, perso1.get("position"))

        perso2.animer()
        image_actuelle = perso2.frames[perso2.action_courante][perso2.frame_index]
        ecran.blit(image_actuelle, perso2.get("position"))
        dessiner_barre_vie(ecran, perso1, 50, 500)
        dessiner_barre_vie(ecran, perso2, 600, 500)

        dessiner_tour(ecran, joueur_actif)

        menu.afficher(ecran)
        pygame.display.flip()

        if perso2.get("pv_courant") <= 0:
            return ecran_fin(perso1)
        if perso1.get("pv_courant") <= 0:
            return ecran_fin(perso2)
        
def miniature_arene(nom):
    image = pygame.image.load("images/arenes/" + nom + ".jpg").convert()
    return pygame.transform.scale(image, (150, 90))

def ecran_accueil():
    bouton_start = pygame.Rect(320, 200, 200, 50)
    menu = MenuBoutons(100, 270, [(nom, miniature_arene(nom)) for nom in arenes])
    menu.selection = arenes[0]

    continuer = True
    while continuer:
        ecran.fill((20, 20, 40))
        couleur_actuelle = COULEUR_BOUTON_SURVOL if survol_bouton(bouton_start) else COULEUR_BOUTON
        pygame.draw.rect(ecran, couleur_actuelle, bouton_start)
        texte_start = police.render("Start", True, COULEUR_TEXTE)
        ecran.blit(texte_start, (390, 215))
        menu.afficher(ecran)

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                continuer = False
            if event.type == pygame.QUIT:
                continuer = False
            if event.type == pygame.MOUSEBUTTONDOWN and bouton_start.collidepoint(event.pos):
                    return jeu(menu.selection)
            menu.gerer_clic(event)

        pygame.display.flip()


if __name__ == "__main__":
    '''def test_personnage():
        print("Nom :", perso1.get("nom"))
        print("PV courants :", perso1.get("pv_courant"))'''
    
    FRAMES_PERSO1: dict[str, int] = {"idle": 10, "marche": 16, "attaque": 7, "hurt": 4}
    FRAMES_PERSO2: dict[str, int] = {"idle": 4, "marche": 7, "attaque": 6, "hurt": 5}
    perso1 = Personnage("Matteo O. Algo", (100, 300), "images/perso1/Sprites", FRAMES_PERSO1, (150, 150), 250, 20)
    perso2 = Personnage("The Keis", (600, 300), "images/perso2/Sprites", FRAMES_PERSO2, (150, 150), 250, 25)
    #perso2.animer()
    ecran.blit(perso1.frames[perso1.action_courante][perso1.frame_index], perso1.get("position"))
    ecran.blit(perso2.frames[perso2.action_courante][perso2.frame_index], perso2.get("position"))

    #jeu("planete-jupiter-2")

    ecran_accueil()
    pygame.quit()
