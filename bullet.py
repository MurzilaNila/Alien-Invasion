import pygame
from pygame.sprite import Sprite

class Bullet(Sprite):
	"""Класс для управления снарядами, выпущенными кораблем"""

	def __init__(self, ai_game):
		"""Создает объект снарядов в текущей позиции корабля."""
		super().__init__()
		self.screen = ai_game.screen
		self.ai_game = ai_game
		self.color = self.ai_game.settings.bullet_color

		# Создание снаряда в позиции (0,0) и назначение правильной позиции.
		self.rect = pygame.Rect(0, 0, self.ai_game.settings.bullet_width, self.ai_game.settings.bullet_height)
		self.rect.midtop = ai_game.ship.rect.midtop

		# Позиция снаряда хранится в вещественном формате.
		self.y = float(self.rect.y)

	def update(self):
		"""Перемещает снаряд вверх по экрану."""
		self.y -= self.ai_game.settings.bullet_speed
		# Обновление позиции прямоугольника.
		self.rect.y = self.y 
		if self.rect.bottom < 0:
			self.kill()

	def draw_bullet_on_surface(self, surface):
		"""Вывод снаряда на экран"""
		fill_frame = self.rect.inflate(2, 2)
		pygame.draw.rect(surface, (255, 255, 0), fill_frame)
		pygame.draw.rect(surface, self.color, self.rect)



