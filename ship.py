import pygame


class Ship():
	"""Класс для управления кораблем."""

	def __init__(self, ai_game):
		self.ai_game = ai_game

		"""Инициализирует корабль и задает его начальную позицию."""
		self.screen = self.ai_game.screen
		self.screen_rect = self.ai_game.screen.get_rect() # get_rect() строит вокруг объекта прямоугльник для удобной постановки на нужные позиции

		# Загружает изображение корабля и получает прямоугольник.
		self.image = pygame.image.load(self.ai_game.game_logic.resource_path('images/shipPlayer.png')).convert_alpha()
		self.rect = self.image.get_rect()
		# Каждый новый корабль появляется у нижнего края экрана.
		self.rect.midbottom = self.screen_rect.midbottom

		# Флаги движения
		self.moving_right = False
		self.moving_left = False
		self.moving_up = False
		self.moving_down = False

		# Настроики скорости
		self.base_speed = 6.5
		self.nitro_speed = 12.5
		self.current_speed = self.base_speed
		self.x = float(self.rect.x)
		self.y = float(self.rect.y)

		# контроль нитро
		self.max_stamina = 100.0  # Максимум энергии
		self.stamina = 100.0      # Текущая энергия
		self.sprint_cost = 0.5    # Сколько тратим за один кадр
		self.regen_rate = 0.2     # Сколько восстанавливаем за один кадр

		# Жизни корабля
		self.max_health = 100.0
		self.health = 100.0
		self.damage = 25

		# Бафф состояния (двойной выстрел и ускорения)
		self.buff_active = False
		self.buff_end_time = 0

		# Создаем временную поверхность цветом с прозрачности
		# Флаг pygame.SRCALPHA включает поддержку прозрачности
		self.aim_surface = pygame.Surface((2, 1200), pygame.SRCALPHA)
		self.aim_surface.fill((255, 0, 0, 128))


	def update(self):
		# Получаем состояние всех клавиш
		keys = pygame.key.get_pressed() # get_pressed() проверяет зажата ли клавиша прямо сейчас

		# Определяем текущую скорость
		if keys[pygame.K_LSHIFT] and self.stamina > 0:
			self.current_speed = self.nitro_speed
			self.stamina -= self.sprint_cost # Тратим энергию
		else:
			self.current_speed = self.base_speed
        	# Восстанавливаем энергию, если она меньше максимума
			if self.stamina < self.max_stamina:
				self.stamina += self.regen_rate	

		# Двигаем корабль по x
		if self.moving_right and self.rect.right < self.screen_rect.right:
			self.x += self.current_speed
		if self.moving_left and self.rect.left > 0:
			self.x -= self.current_speed

		# Двигаем корабль по y
		if self.moving_up and self.rect.top > 0:
			self.y -= self.current_speed
		if self.moving_down and self.rect.bottom < self.screen_rect.bottom:
			self.y += self.current_speed

		# Обновляем основную координату
		self.rect.x = self.x
		self.rect.y = self.y

		# Проверка времени баффа
		if self.buff_active:
			self.stamina = 100.0
			if pygame.time.get_ticks() > self.buff_end_time:
				self.ai_game.game_sounds.play_sound("buff_down")
				self.buff_active = False

	def blitme_on_surface(self, surface):
		"""Рисует корабль в текущей позциции"""
		surface.blit(self.image, self.rect)

	def stamina_bar_on_surface(self, surface):
		"""Отрисовка стамина-бара"""
		bar_width = 5
		bar_height = 100

		# Вычесляем пропорции текущей стамины
		fill_height = (self.stamina / self.max_stamina) * bar_height

		# Определяем цвет нитро
		if self.buff_active:
			fill_height = bar_height
			color = (0, 255, 255) # неоново-голубой
		else:
			color = (255, 211, 67)

		# Позиция бара (чуть ниже корабля)
		# x - центр корабля минус половина ширины бара
		# y - нижний край корабля плюс отступ
		bar_x = self.ai_game.settings.screen_width - bar_width - 10
		bar_y = self.ai_game.settings.screen_height - bar_height - 10

		# Рисуем обводку для бара спринта
		fill_frame = pygame.Rect(bar_x - 1, bar_y - 1, bar_width + 2, bar_height + 2)
		pygame.draw.rect(surface, (255, 0, 0), fill_frame, width=1) # width рисует толко контур

		# Рисуем подложку (серый пустой прямоугольник)
		back_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
		pygame.draw.rect(surface, (50, 50, 50), back_rect)

		# Рисуем заполнение (цветной прямоугольник)
		fill_rect = pygame.Rect(bar_x, bar_y + (bar_height - fill_height), bar_width, fill_height)
		pygame.draw.rect(surface, color, fill_rect)

	def health_bar_on_surface(self, surface):
		"""Отрисовка жизни-бара"""
		bar_health_width = 50
		bar_health_height = 6

		fill_health = (self.health / self.max_health) * bar_health_width

		if (self.health / self.max_health) <= 0.3:
			color_health = (255, 0, 0)
		else:
			color_health = (0, 255, 0)

		bar_x = self.rect.centerx - (bar_health_width / 2)
		bar_y = self.rect.bottom

		# Ограничение бара что бы не выходил за экран
		if bar_x < 0:
			bar_x = 1
		if bar_x + bar_health_width > self.ai_game.settings.screen_width:
			bar_x = self.ai_game.settings.screen_width - bar_health_width - 1
		if bar_y + bar_health_height > self.ai_game.settings.screen_height:
			bar_y = self.ai_game.settings.screen_height - bar_health_height - 1

		# Рисуем обводку для бара спринта
		fill_health_frame = pygame.Rect(bar_x - 2, bar_y - 2, bar_health_width + 4, bar_health_height + 4)
		pygame.draw.rect(surface, (255, 192, 203), fill_health_frame, width=4) # width рисует толко контур

		# Рисуем подложку (серый пустой прямоугольник)
		back_rect = pygame.Rect(bar_x, bar_y, bar_health_width, bar_health_height)
		pygame.draw.rect(surface, (50, 50, 50), back_rect)

		fill_health_rect = pygame.Rect(bar_x, bar_y, fill_health, bar_health_height)
		pygame.draw.rect(surface, color_health, fill_health_rect)

	def aim_on_surface(self, surface):
		"""Прицел для удобства"""
		aim_height = 1200
		aim_width = 2

		aim_x = self.rect.centerx
		aim_y = self.rect.top - aim_height

		surface.blit(self.aim_surface, (aim_x, aim_y))

	def reset_ship(self):
		"""Возвращает корабль в начальное состояние"""
		self.rect.midbottom = self.screen_rect.midbottom
		self.x = float(self.rect.x)
		self.y = float(self.rect.y)
		self.health = self.max_health
		self.stamina = self.max_stamina
		self.buff_active = False
		self.buff_end_time = pygame.time.get_ticks()

