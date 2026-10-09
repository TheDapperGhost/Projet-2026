import pygame  # noqa: I001
import os  # noqa: F401

pygame.init()
#### Paramètres liés à la fenêtre ####
largeur, hauteur = 850, 600
ecran = pygame.display.set_mode((largeur, hauteur))
pygame.display.set_caption("Combat - Pokémon tour par tour")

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
    # À compléter !
    result = 0
    for i in frames_par_action.values():
        result += i
    return result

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
        for action in ["IDLE", "RUN", "ATTACK", "HURT"]:
            self.frames[action] = charger_feuille_sprites(
                dossier_images + "/" + action + ".png",
                frames_par_action[action], taille_sprite)
        self.dernier_changement = pygame.time.get_ticks()

        # Définitions
        self.nom: str = nom
        self.position: tuple[int] = position
        self.pv_initial = pv_initial
        self.force : int= force
        self.en_defense: bool = False


    # Ajoutez ici vos accesseurs
    def get(self, value: str):
        return getattr(self, value)
    
    def set(self, content_to_modify: str, value:str):
        setattr(self, content_to_modify, value)


if __name__ == "__main__":
    FRAMES_PERSO1: dict[str, int] = {"IDLE": 10, "RUN": 16, "ATTACK": 7, "HURT": 4}
    perso1 = Personnage("Lithia la Féroce", (100, 300), "images/perso1/Sprites", FRAMES_PERSO1, (150, 150), 250, 20)
    print("Nom :", perso1.get("nom"))
    print("PV courants :", perso1.get("pv_courant"))
    perso1 = Personnage("Lithia la Féroce", (100, 300), "images/perso1", FRAMES_PERSO1, (150, 150), 250, 20)
    print("Nom :", perso1.get("nom"))
    print("PV courants :", perso1.get("pv_courant"))
