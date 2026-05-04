class Setting():
	"""Класс для хранения всех настроек игры Alien Invasion."""

	def __init__(self):
		# Настроики экрана
		self.screen_width = 1200
		self.screen_height = 800
		self.bg_color = (26, 43, 99)

		# Параметры снаряда
		self.bullet_speed = 3
		self.bullet_width = 3
		self.bullet_height = 15
		self.bullet_color = (60, 60, 60)
		self.bullets_allowed = 8
		# Время перерыва выстрела и время последнего выстрела
		self.shot_dealy = 500
		self.last_shot_time = 0
		