import pygame
import pytmx
import os

pygame.init()

# =========================
# CONFIGURACIÓN GENERAL
# =========================
ANCHO, ALTO = 800, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Plataformas con colisión automática")

clock = pygame.time.Clock()
GRAVEDAD = 0.5
VELOCIDAD = 5

# =========================
# CARGAR TMX
# =========================
tmx_data = pytmx.load_pygame("Plataformapygame.tmx")

tile_width = tmx_data.tilewidth
tile_height = tmx_data.tileheight

# =========================
# GENERAR RECTÁNGULOS DE COLISIÓN A PARTIR DE LOS TILES
# =========================
collision_rects = []

for layer in tmx_data.layers:
    if hasattr(layer, "data"):  # Es una capa de tiles
        for y, row in enumerate(layer.data):
            for x, gid in enumerate(row):
                if gid != 0:  # Tile sólido
                    rect = pygame.Rect(x * tile_width, y *
                                       tile_height, tile_width, tile_height)
                    collision_rects.append(rect)

# =========================
# FUNCIONES
# =========================


def draw_map(surface):
    """Dibuja el mapa tile por tile"""
    for layer in tmx_data.layers:
        if hasattr(layer, "data"):
            for y, row in enumerate(layer.data):
                for x, gid in enumerate(row):
                    if gid != 0:
                        tile = tmx_data.get_tile_image_by_gid(gid)
                        if tile:
                            surface.blit(
                                tile, (x * tile_width, y * tile_height))


# ============================================================
#                 CLASE PLAYER ANIMADO
# ============================================================
class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        # Cargar animaciones
        self.anim_idle = self.cargar_animaciones("Skull/Base")
        self.anim_walk = self.cargar_animaciones("Skull/Walk")
        self.anim_jump = self.cargar_animaciones("Skull/Jump")

        self.frame = 0
        self.image = self.anim_idle[0]
        self.rect = self.image.get_rect(topleft=(x, y))

        # Físicas
        self.vel_y = 0
        self.en_suelo = False
        self.facing_right = True

    def cargar_animaciones(self, folder):
        frames = []
        path = folder

        for file in sorted(os.listdir(path)):
            if file.endswith(".png"):
                img = pygame.image.load(
                    os.path.join(path, file)).convert_alpha()
                frames.append(img)

        return frames

    def mover_y_colision(self, dx, dy):
        """Mueve al jugador y colisiona como tu sistema original"""
        self.rect.x += dx
        for rect in collision_rects:
            if self.rect.colliderect(rect):
                if dx > 0:
                    self.rect.right = rect.left
                if dx < 0:
                    self.rect.left = rect.right

        # Movimiento vertical
        self.rect.y += dy
        self.en_suelo = False

        for rect in collision_rects:
            if self.rect.colliderect(rect):
                if dy > 0:  # cayendo
                    self.rect.bottom = rect.top
                    self.en_suelo = True
                    dy = 0
                if dy < 0:
                    self.rect.top = rect.bottom
                    dy = 0

        return dy

    def update(self):
        keys = pygame.key.get_pressed()

        dx = 0
        if keys[pygame.K_LEFT]:
            dx = -VELOCIDAD
            self.facing_right = False
        if keys[pygame.K_RIGHT]:
            dx = VELOCIDAD
            self.facing_right = True

        # Gravedad
        self.vel_y += GRAVEDAD
        if self.vel_y > 10:
            self.vel_y = 10

        # Salto
        if keys[pygame.K_SPACE] and self.en_suelo:
            self.vel_y = -10

        # Movimiento y colisiones
        self.vel_y = self.mover_y_colision(dx, self.vel_y)

        # Animación
        self.animate(dx)

    def animate(self, dx):
        self.frame += 0.15

        if not self.en_suelo:
            anim = self.anim_jump
        elif dx != 0:
            anim = self.anim_walk
        else:
            anim = self.anim_idle

        if self.frame >= len(anim):
            self.frame = 0

        img = anim[int(self.frame)]

        # Voltear si mira a la izquierda
        if not self.facing_right:
            img = pygame.transform.flip(img, True, False)

        self.image = img


# =========================
# INICIALIZAR PLAYER
# =========================
player = Player(100, 100)
player_group = pygame.sprite.Group(player)

# =========================
# LOOP PRINCIPAL
# =========================
running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Actualizar jugador
    player_group.update()

    # =========================
    # DIBUJAR
    # =========================
    pantalla.fill((100, 100, 255))
    draw_map(pantalla)

    player_group.draw(pantalla)

    pygame.display.flip()

pygame.quit()
