# Added after submission by Claude (Anthropic), Dec 6, 2026.
from cmu_graphics import drawRect
from random import uniform
from constants import MAX_PARTICLES


class Particle:
    """A small square that drifts, falls and fades out."""

    def __init__(self, x, y, vx, vy, life, size, color, gravity):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.maxLife = life
        self.size = size
        self.color = color
        self.gravity = gravity

    def update(self):
        """Move one step and return whether the particle is still visible."""
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.vx *= 0.92
        self.life -= 1
        return self.life > 0

    def draw(self, camera):
        opacity = int(100 * self.life / self.maxLife)
        drawRect(self.x - camera.x - self.size / 2,
                 self.y - camera.y - self.size / 2,
                 self.size, self.size, fill=self.color, opacity=opacity)


def burst(particles, x, y, count, speed, color, life=24, size=4,
          gravity=0.15, upward=False):
    """Spray particles in every direction (or only upward) from a point."""
    for i in range(count):
        vx = uniform(-speed, speed)
        vy = uniform(-speed, speed)
        if upward:
            vy = -abs(vy) - speed / 3
        particles.append(Particle(x, y, vx, vy, int(life * uniform(0.7, 1.2)),
                                  size, color, gravity))
    trim(particles)


def puff(particles, x, y, count, color, spread=2.5):
    """Low dust that drifts sideways along the ground."""
    for i in range(count):
        vx = uniform(-spread, spread)
        vy = uniform(-1.2, -0.2)
        particles.append(Particle(x + uniform(-6, 6), y, vx, vy,
                                  int(uniform(14, 24)), 3, color, 0.02))
    trim(particles)


def trim(particles):
    """Drop the oldest particles beyond the cap, so drawing stays fast."""
    if len(particles) > MAX_PARTICLES:
        del particles[:len(particles) - MAX_PARTICLES]


def updateParticles(particles):
    return [particle for particle in particles if particle.update()]


def drawParticles(particles, camera):
    for particle in particles:
        particle.draw(camera)
