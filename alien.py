import pygame
from pygame.sprite import Sprite
import math


class Alien(Sprite):
	"""Класс, представляющий одного прищельца."""

	def __init__(self, ai_game):
		"""Инициализирует прищельца и задает его начальную позицию."""
		super().__init__()
		# self.screen = ai_game.screen

		self.ai_game = ai_game

		# Загрузка изображения прищельца и назначение атрибута rect
		self.image = pygame.image.load(self.ai_game.game_logic.resource_path("images/alienShipBlue.png")).convert_alpha()
		self.rect = self.image.get_rect()

		self.y = float(self.rect.y)
		self.x = float(self.rect.x)

	def update(self):
		"""Перемещение прищельца вниз."""
		self.y += self.ai_game.settings.alien_speed_y
		self.rect.y = self.y

		# Вычесляем смещение влево-право
		# Используем self.y чтобы фаза волны зависела от высоты
		offset = self.ai_game.settings.amplitude * math.sin(self.y * self.ai_game.settings.frequency)
		# Обновляем x и добавляем покачивание
		self.rect.x = self.x + offset




