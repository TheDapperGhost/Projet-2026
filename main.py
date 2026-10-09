import pygame  # noqa: I001
import os  # noqa: F401

pygame.init()
print("TESTTTTTTTTTT")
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

FRAMES_PERSO1: dict[str, int] = {"idle": 10, "course": 16, "attaque": 7, "touché": 4}
print("Nombre total de frames :", nombre_total_frames(FRAMES_PERSO1))
