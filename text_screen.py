import pygame

class Experience():

	def __init__(self, ai_game):
		self.screen = ai_game.screen
		self.screen_rect = self.screen.get_rect()
		self.font = pygame.font.SysFont(None, 48)


		self.alien_points = 50
		self.amount = 0
		self.prep_image()

	def add_points(self):
		"""Увеличивает счет и обновляет изображение"""
		self.amount += self.alien_points
		self.prep_image()

	def prep_image(self):
		"""Превращает числовое значение опыта в графику"""
		# Создаем строку текста
		score_str = str(self.amount)

		# Создаем изображение
		self.image = self.font.render(score_str, True, (255, 215, 0))

		# Задаем позицию
		self.rect = self.image.get_rect()
		self.rect.right = self.screen_rect.right - 20
		self.rect.top = 20

	def draw_experience(self):
		self.screen.blit(self.image, self.rect)


class Button():
	def __init__(self, ai_game, msg):
		"""Инициализирует атрибуты кнопки"""
		self.screen = ai_game.screen
		self.screen_rect = self.screen.get_rect()

		# Назначение размеров и свойств кнопок
		self.width, self.height = 200, 50
		self.button_color = (0, 255, 0)
		self.text_color = (255, 255, 255)
		self.font = pygame.font.SysFont(None, 48)

		# Построение объекта rect кнопки и выравнивание по центру экрана
		self.rect = pygame.Rect(0, 0, self.width, self.height)
		self.rect.center = self.screen_rect.center

		# Сообщение кнопки создается только один раз
		self._prep_msg(msg)

	def _prep_msg(self, msg):
		"""Преобразует msg в прямоугольник и выравнивает текст по центру"""
		self.msg_image = self.font.render(msg, True, self.text_color, self.button_color)
		self.msg_image_rect = self.msg_image.get_rect()
		self.msg_image_rect.center = self.rect.center

	def draw_button(self):
		"""Отображение пустой кнопки и вывод сообщения"""
		self.screen.fill(self.button_color, self.rect)
		self.screen.blit(self.msg_image, self.msg_image_rect)






		