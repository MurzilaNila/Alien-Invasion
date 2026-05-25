import pygame


class Settings():
	"""Класс для хранения всех настроек игры Alien Invasion."""

	def __init__(self):
		# Настроики экрана
		self.screen_width = 1200
		self.screen_height = 800
		self.bg_color = (26, 43, 99)

		# Параметры снаряда
		self.bullet_speed = 5.5
		self.bullet_width = 3
		self.bullet_height = 15
		self.bullet_color = (255, 255, 0)
		self.bullets_allowed = 5
		self.bullet_delay = 200

		# Параметры прищельца
		self.alien_speed_y = 1.5
		self.amplitude = 15 # На сколько пикселей отклоняется (ширина)
		self.frequency = 0.02 # Насколько быстро менять направление (частота)
		# Контроль времени между спавном прищельцев и конец спавна
		self.aliens_waves = 100
		self.aliens_left = self.aliens_waves
		self.aliens_kill = 0
		self.spawn_delay = 3000
		self.initial_spawn_delay = 3000
		self.acceleration_waves = 0.85

		# Параметры движения босса по x
		self.amplitude_boss_x = 400.5
		self.frequency_boss_x = 1.0
		self.boss_final_y = 50 # Конечная точка, где босс замрет
		# Параметры движения босса по y
		self.start_y = 100
		self.amplitude_boss_y = 30.5
		self.frequency_boss_y = 4.0

		# Бафф (Феликс)
		self.buff_spawn_interval = 60000 
		self.buff_duration = 10000
		self.max_buffs_per_game = 2 
		self.buff_speed = 2.0

		self.player_name = ''

		# Очки
		self.alien_points = 50
		self.amount = 0


		