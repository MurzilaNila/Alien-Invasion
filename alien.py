import pygame
from pygame.sprite import Sprite
from settings import Setting
import math

class Alien(Sprite):
	"""Класс, представляющий одного прищельца."""

	def __init__(self, ai_game):
		"""Инициализирует прищельца и задает его начальную позицию."""
		super().__init__()
		self.screen = ai_game.screen

		# Загрузка изображения прищельца и назначение атрибута rect
		self.image = pygame.image.load("images/alienShipBlue.png")
		self.rect = self.image.get_rect()

		self.y = float(self.rect.y)
		self.settings = ai_game.setting
		self.x = float(self.rect.x)

	def update(self):
		"""Перемещение прищельца вниз."""
		self.y += self.settings.alien_speed_y
		self.rect.y = self.y

		# Параметры покачивания
		amplitude = 15 # На сколько пикселей отклоняется (ширина)
		frequency = 0.02 # Насколько быстро менять направление (частота)

		# Вычесляем смещение влево-право
		# Используем self.y чтобы фаза волны зависела от высоты
		offset = amplitude * math.sin(self.y * frequency)
		# Обновляем x и добавляем покачивание
		self.rect.x = self.x + offset




