import pygame
import os
import time
import json
import random
from pygame.sprite import Sprite


class Experience():
	"""Создание класса очков"""

	def __init__(self, ai_game):
		self.ai_game = ai_game
		self.screen = ai_game.screen
		self.screen_rect = self.screen.get_rect()
		self.font = pygame.font.SysFont(None, 48)


		self.ai_game.settings.alien_points = 50
		self.ai_game.settings.amount = 0
		self.prep_image()

	def add_points(self):
		"""Увеличивает счет и обновляет изображение"""
		self.ai_game.settings.amount += self.ai_game.settings.alien_points
		self.prep_image()

	def prep_image(self):
		"""Превращает числовое значение опыта в графику"""
		# Создаем строку текста
		score_str = str(self.ai_game.settings.amount)

		# Создаем изображение
		self.image = self.font.render(score_str, True, (255, 215, 0))

		# Задаем позицию
		self.rect = self.image.get_rect()
		self.rect.right = self.screen_rect.right - 20
		self.rect.top = 20

	def draw_experience_on_surface(self, surface):
		surface.blit(self.image, self.rect)


class Button():
	def __init__(self, ai_game, msg):
		"""Инициализирует атрибуты кнопки"""
		self.is_active = False
		self.screen = ai_game.screen
		self.screen_rect = self.screen.get_rect()

		# Назначение размеров и свойств кнопок
		self.width, self.height = 200, 50
		self.base_color = (119, 158, 203)
		self.hover_color = (65, 74, 76) # цвет при наведении
		self.button_color = self.base_color

		self.text_color = (255, 255, 255)
		self.font = pygame.font.SysFont(None, 48)

		# Построение объекта rect кнопки и выравнивание по центру экрана
		self.rect = pygame.Rect(0, 0, self.width, self.height)
		self.rect.center = self.screen_rect.center

		# Сообщение кнопки создается только один раз
		self._prep_msg(msg)

	def _prep_msg(self, msg):
		"""Преобразует msg в прямоугольник и выравнивает текст по центру"""
		self.msg_image = self.font.render(msg, True, self.text_color)
		self.msg_image_rect = self.msg_image.get_rect()
		self.msg_image_rect.center = self.rect.center

	def check_hover(self, mouse_pos):
		"""Проверяет, находится ли мышь над кнопкой и меняет цвет"""
		if self.rect.collidepoint(mouse_pos) or self.is_active:
			self.button_color = self.hover_color
		else:
			self.button_color = self.base_color

	def draw_button_on_surface(self, surface):
		"""Отображение пустой кнопки и вывод сообщения"""
		surface.fill(self.button_color, self.rect)
		self.msg_image_rect.center = self.rect.center
		surface.blit(self.msg_image, self.msg_image_rect)


class Explosion(pygame.sprite.Sprite):

	# Список, где будет храниться загруженные кадры
	_frames = []
	# Словарь-кеш для хранения уже отмасштабированных кадров
	# Ключом будет кортеж размера (ширина, высота), а значение список картинок
	_cached_sizes = {}

	def __init__(self, ai_game, center, size=(100, 100)):
		super().__init__()
		# Если кадры еще не загружены, загружаем их один раз
		if not Explosion._frames:
			self._load_frames(ai_game)

		# Проверяем есть ли в кеше взрыв такого размера
		if size not in Explosion._cached_sizes:
			Explosion._cached_sizes[size] = [pygame.transform.scale(frame, size) for frame in Explosion._frames]

		# Забираем готовый набор картинок из кеша
		self.images = Explosion._cached_sizes[size]

		self.frame_index = 0
		self.image = self.images[self.frame_index]
		self.rect = self.image.get_rect(center=center)

		self.last_update = pygame.time.get_ticks()
		self.frame_rate = 50 # скорость анимации

	@classmethod
	def _load_frames(cls, ai_game):
		"""Внутренний метод для загрузки и подготовки картинок"""
		if cls._frames:
			return

		for i in range(1, 13):
			filename = f"sprite_{i}.png"
			path = os.path.join('images', 'explosion', filename)
			# Конвертируем с альфа-канала для оптимизации отрисовка
			img = pygame.image.load(ai_game.game_logic.resource_path(path)).convert_alpha()
			Explosion._frames.append(img)


	def update(self):
		"""Метод для смены кадров"""
		now = pygame.time.get_ticks()
		if now - self.last_update > self.frame_rate:
			self.last_update = now
			self.frame_index += 1

			if self.frame_index >= len(Explosion._frames):
				self.kill() # Удаляем спрайт после последнего кадра
			else:
				self.image = self.images[self.frame_index]


class Title():

	def __init__(self, ai_game, msg, color, size_text, y, x=None):
		self.msg = msg
		self.color = color
		self.size_text = size_text
		self.ai_game = ai_game
		self.screen = self.ai_game.screen
		self.screen_rect = self.screen.get_rect()

		self.font = pygame.font.SysFont(None, self.size_text)

		self.text_msg = self.font.render(self.msg, True, self.color)

		self.text_msg_rect = self.text_msg.get_rect()

		if x == None:
			self.text_msg_rect.center = self.screen_rect.center
		else:
			self.text_msg_rect.x = x
		self.text_msg_rect.y = y #150

	def title_text(self, surface):
		surface.blit(self.text_msg, self.text_msg_rect)

	def draw_name_input(self):
		self.ai_game.screen.fill(self.ai_game.settings.bg_color)

		# Шрифт для приглашения
		font = pygame.font.SysFont(None, self.size_text)
		prompt_img = font.render(self.msg, True, self.color)
		prompt_rect = prompt_img.get_rect(center=(self.ai_game.settings.screen_width/2, 300))

		# Шрифт для ника
		name_img = font.render(self.ai_game.settings.player_name + "|", True, (255, 215, 0))
		name_rect = name_img.get_rect(center=(self.ai_game.settings.screen_width/2, 400))

		self.ai_game.screen.blit(prompt_img, prompt_rect)
		self.ai_game.screen.blit(name_img, name_rect)

		# Подсказка
		hint_font = pygame.font.SysFont(None, 24)
		hint_img = hint_font.render("Press ENTER to continue", True, (200, 200, 200))
		self.ai_game.screen.blit(hint_img, (self.ai_game.settings.screen_width/2 - 100, 500))


class ScoreBoard():

	def __init__(self, ai_game):
		self.ai_game = ai_game
		self.screen = ai_game.screen
		self.font = pygame.font.SysFont(None, 35)
		self.personal_font = pygame.font.SysFont(None, 40)

	def draw_top_15_on_surface(self, surface):
		filename = self.ai_game.game_end.get_scores_path()
		try:
			with open(filename, 'r', encoding='utf-8') as f:
				encoded = f.read()
				scores = self.ai_game.game_logic.decode_scores(encoded)
				if not isinstance(scores, list):
					scores = []
		except:
			scores = []

		# Если данные пустые или не в том формате
		if not isinstance(scores, list):
			return

		# Поиск личного рекорда текущего игрока на текущей сложности
		current_name = self.ai_game.settings.player_name.strip()
		diff_names = {1: "Easy", 2: "Normal", 3: "Hard"}
		current_diff = diff_names.get(self.ai_game.difficulty_game, "Easy")

		personal_best = 0
		player_found = False

		# Цикл проверяет все записи без остановки
		for entry in scores:
			if entry['name'] == current_name and entry['diff'] == current_diff:
				personal_best = max(personal_best, entry['score'])
				player_found = True

		# Если игрок найден или не найден
		if player_found:
			score_text = str(personal_best)
		else:
			score_text = "0"

		# Рисуем надпись с личным рекордом
		pb_text = f"Your Best \n{current_name}: {score_text} ({current_diff})"
		pb_img = self.font.render(pb_text, True, (255, 215, 0))
		surface.blit(pb_img, (500, 10))

		# Сортировка словаря по значению score
		sorted_scores = sorted(scores, key=lambda item: item['score'], reverse=True)[:15]

		# Начальный отступ для общего списка
		y_offset = 80
		for i, entry in enumerate(sorted_scores):
			text = f"{i+1}. {entry['name']}: {entry['score']} ({entry['diff']})"
			img = self.font.render(text, True, (255, 255, 255))
			surface.blit(img, (500, y_offset))
			y_offset += 40


class ScreenShake():

	def __init__(self, ai_game):
		self.ai_game = ai_game
		self.screen = ai_game.screen
		self.screen_rect = self.screen.get_rect()
		# Сила тряски
		self.shake_amount = 0
		# время тряски
		self.shake_decay = 0.8


	def start_shake(self, intensity, decay=0.8):
		"""Запускает тряску с определенной силой."""
		self.shake_amount = intensity
		self.shake_decay = decay

	def get_shake_offset(self):
		"""Вычисляет текущее случайное смещение и уменьшает силу тряски"""
		if self.shake_amount > 0.1:
			offset_x = random.uniform(-self.shake_amount, self.shake_amount)
			offset_y = random.uniform(-self.shake_amount, self.shake_amount)

			# Уменьшает силу тряски
			self.shake_amount *= self.shake_decay
			return offset_x, offset_y

		self.shake_amount = 0
		return 0, 0