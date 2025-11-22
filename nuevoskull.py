import pygame
import pytmx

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


# =========================
# PLAYER
# =========================
player = pygame.Rect(100, 100, 32, 32)
vel_y = 0
en_suelo = False


def mover_y_colision(player, dx, dy):
    """Mueve al jugador y aplica colisiones con los tiles sólidos."""
    global en_suelo

    # Movimiento horizontal
    player.x += dx
    for rect in collision_rects:
        if player.colliderect(rect):
            if dx > 0:  # derecha
                player.right = rect.left
            if dx < 0:  # izquierda
                player.left = rect.right

    # Movimiento vertical
    player.y += dy
    en_suelo = False

    for rect in collision_rects:
        if player.colliderect(rect):
            if dy > 0:  # cayendo
                player.bottom = rect.top
                en_suelo = True
                dy = 0
            if dy < 0:  # subiendo
                player.top = rect.bottom
                dy = 0

    return dy  # devolver velocidad corregida


# =========================
# LOOP PRINCIPAL
# =========================
running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Movimiento horizontal
    keys = pygame.key.get_pressed()
    dx = 0
    if keys[pygame.K_LEFT]:
        dx = -VELOCIDAD
    if keys[pygame.K_RIGHT]:
        dx = VELOCIDAD

    # Gravedad
    vel_y += GRAVEDAD
    if vel_y > 10:
        vel_y = 10

    # Salto
    if keys[pygame.K_SPACE] and en_suelo:
        vel_y = -10

    # Movimiento con colisiones
    vel_y = mover_y_colision(player, dx, vel_y)

    # =========================
    # DIBUJAR
    # =========================
    pantalla.fill((100, 100, 255))

    draw_map(pantalla)

    pygame.draw.rect(pantalla, (255, 0, 0), player)

    pygame.display.flip()

pygame.quit()
