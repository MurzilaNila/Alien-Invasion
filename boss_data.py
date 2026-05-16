import pygame
from pygame.sprite import Sprite
import math

class Boss(Sprite):

	def __init__(self, ai_game):
		super().__init__()
		self.ai_game = ai_game

		self.screen = self.ai_game.screen
		self.screen_rect = self.ai_game.screen.get_rect()

		self.image = pygame.image.load("images/boss.png")
		self.rect = self.image.get_rect()

		# Начальная позиция
		self.rect.centerx = self.screen_rect.centerx
		self.rect.bottom = 0
		self.y = float(self.rect.y)

		self.current_amplitude_x = 0.0
		self.current_amplitude_y = 0.0

		# Жизни
		self.max_health = 600.0
		self.health = 600.0
		self.damage = 100


	def health_boss_bar_on_surface(self, surface):
		bar_health_width = 15
		bar_health_height = 700

		bar_x = 30
		bar_y = 50

		health_ratio = max(0, min(self.health / self.max_health, 1))
		fill_height = health_ratio * bar_health_height

		if (self.health / self.max_health) <= 0.3:
			color_health = (255, 0, 0)
		elif (self.health / self.max_health) <= 0.5:
			color_health = (255, 255, 0)
		else:
			color_health = (0, 255, 0)

		full_rect = pygame.Rect(bar_x, bar_y, bar_health_width, bar_health_height)

		fill_rect = pygame.Rect(bar_x, bar_y + (bar_health_height - fill_height), bar_health_width, fill_height)

		pygame.draw.rect(surface, (40, 40, 40), full_rect)

		pygame.draw.rect(surface, color_health, fill_rect)

		pygame.draw.rect(surface, (255, 255, 255), full_rect, width=2)



	def update_position_boss(self):
		if self.ai_game.not_damage_boss:
			# Медленно выплываем сверху
			self.y += 1.0 # Скорость появления
			self.rect.y = self.y
			self.ai_game.shake.start_shake(40)
			self.ai_game.flash_alpha = 150
			# Если дошли до нужной точки
			if self.rect.y >= self.ai_game.settings.boss_final_y:
				self.ai_game.not_damage_boss = False

		elif self.ai_game.boss_rage:
			# Постепенно увеличиваем амплитуду до той, что в настроиках
			if self.current_amplitude_x < self.ai_game.settings.amplitude_boss_x:
				self.current_amplitude_x += 10.0 # скорость нарастания рывков
				self.ai_game.shake.start_shake(20)
				self.ai_game.flash_alpha = 150

			time_factor = pygame.time.get_ticks() * 0.001
			offset_x = self.current_amplitude_x * math.sin(time_factor * self.ai_game.settings.frequency_boss_x)
			self.rect.centerx = self.screen_rect.centerx + offset_x

			offset_y = self.ai_game.settings.amplitude_boss_y * math.cos(time_factor * self.ai_game.settings.frequency_boss_y)
			self.rect.centery = self.ai_game.settings.start_y + offset_y
		else:
			time_factor = pygame.time.get_ticks() * 0.001
			offset_y = self.ai_game.settings.amplitude_boss_y * math.cos(time_factor * self.ai_game.settings.frequency_boss_y)
			self.rect.centery = self.ai_game.settings.start_y + offset_y


	def blitme_boss_on_surface(self, surface):
		surface.blit(self.image, self.rect)


	def reset_boss(self):
		"""Возвращает босса в начальное состояние"""
		self.rect.centerx = self.screen_rect.centerx
		self.rect.bottom = 0
		self.current_amplitude_x = 0.0
		self.current_amplitude_y = 0.0
		self.y = float(self.rect.y)
		self.health = self.max_health


