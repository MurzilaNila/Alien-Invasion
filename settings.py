import pygame

class Setting():
	"""Класс для хранения всех настроек игры Alien Invasion."""

	def __init__(self):
		# Настроики экрана
		self.screen_width = 1200
		self.screen_height = 800
		self.bg_color = (26, 43, 99)

		# Параметры снаряда
		self.bullet_speed = 6
		self.bullet_width = 3
		self.bullet_height = 15
		self.bullet_color = (60, 60, 60)
		self.bullets_allowed = 5

		# Параметры прищельца
		self.alien_speed_y = 1.5

		# Контроль времени между спавном прищельцев и конец спавна
		self.end_delay = 120_000
		self.spawn_delay = 3000
		self.initial_spawn_delay = 100


		