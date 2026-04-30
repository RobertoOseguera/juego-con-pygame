# Western Shooter Game

Un juego de disparos western avanzado creado con Pygame Zero.

## Características
- Jugador con movimiento WASD
- Sistema de balas con recarga
- Múltiples tipos de enemigos: básicos, rápidos, tanques, tiradores
- 6 mapas progresivos con dificultad creciente
- Power-ups: munición, vida, poder especial
- Sistema de sonidos y música
- HUD mejorado con barras de vida
- Estados de juego: jugando, game over, victoria

## Controles
- **WASD**: Mover jugador
- **ESPACIO**: Disparar
- **R**: Recargar
- **G**: Activar poder especial
- **T**: Reiniciar juego (en game over/victoria)

## Archivos necesarios

### Imágenes (carpeta `images/`)
- `cowboy.png`: Sprite del jugador
- `bandit.png`: Sprite de enemigo básico
- `bullet.png`: Sprite de bala
- `powerup.png`: Sprite de power-up
- `pradera.png`: Fondo mapa 1
- `desierto.png`: Fondo mapa 2
- `nieve.png`: Fondo mapa 3
- `pantano.png`: Fondo mapa 4
- `canon.png`: Fondo mapa 5
- `fortaleza.png`: Fondo mapa 6

### Sonidos (carpeta `sounds/`)
- `shoot.wav`: Sonido de disparo
- `reload.wav`: Sonido de recarga
- `hit.wav`: Sonido de daño
- `enemy_die.wav`: Sonido muerte enemigo
- `pickup.wav`: Sonido recoger power-up
- `power_up.wav`: Sonido activar poder
- `level_up.wav`: Sonido cambiar mapa
- `game_over.wav`: Sonido game over
- `win.wav`: Sonido victoria
- `background.wav`: Música de fondo

## Cómo ejecutar
1. Instala Pygame Zero: `pip install pgzero`
2. Instala Pygame (viene incluido con pgzero): `pip install pygame`
3. Coloca los archivos en las carpetas correspondientes
4. **Ejecuta con**: `pgzrun game.py` (NO uses `python game.py`)

**Nota**: Si faltan assets (imágenes/sonidos), el juego funcionará pero sin gráficos/sonidos. Descarga los assets de los enlaces abajo.

## Descargar assets gratuitos
- Imágenes: https://opengameart.org, https://kenney.nl/assets
- Sonidos: https://freesound.org, https://opengameart.org (sección audio)

¡Disfruta el juego!</content>
<parameter name="filePath">c:\Users\kL\Desktop\proyectokodlandpython\README.md