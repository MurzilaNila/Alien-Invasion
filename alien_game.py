import pygame
from settings import Setting as Sett
from ship import Ship
from text_screen import Experience as exp
from text_screen import Button as but
from lose_game import LoseGame as LG
from game_logic import GameLogic as GL
from check_events import EventHandler as EH



class AlienInvasion:
	"""Класс для управления ресурсами и поведением игры."""

	def __init__(self):
		"""Инициализирует игру и создает игровые ресурсы."""
		pygame.init()

		# Передает атрибуты экземляра Setting в переменную setting
		self.setting = Sett()


		# Создает игровой экран с разрешением указанным в классе Setting
		self.screen = pygame.display.set_mode((self.setting.screen_width, self.setting.screen_height))
		# Устанавливает название окна в левом верхнем углу
		pygame.display.set_caption('Alien Invasion')

		# Загрузка игрового фона, скорость и начальные координаты
		self.bg_image = pygame.image.load('images/screen_game.png').convert()
		self.bg_image = pygame.transform.scale(self.bg_image, (self.setting.screen_width, self.setting.screen_height))
		self.bg_speed = 2
		self.bg_y = 0


		self.but = but(self, 'Start')

		self.eventhandler = EH(self)

		# Передает атрибуты и методы класса Ship в ship
		self.ship = Ship(self)

		self.exp = exp(self)

		self.game_logic = GL(self)

		self.lose_game = LG(self)


		self.start_game = False

		# Создает экземляр часов для одинаковой скорости на разных пк
		self.clock = pygame.time.Clock()

		# Флеш при уроне игроку
		self.flash_alpha = 0

		self.last_alien_spawn = pygame.time.get_ticks()

		# Группа хранения всех летящих снарядов
		self.bullets = pygame.sprite.Group()
		# Группа хранения все прищельцев
		self.aliens = pygame.sprite.Group()


	def run_game(self):
		"""Запуск основного цикла игры."""
		while True:
			# Отслеживание событий клавиатуры и мыши
			self.eventhandler.check_events()
			if 	self.start_game:
				# Спавн прищельцев через промежуток
				self.game_logic.current_time()
				# Обновление состояние пуль
				self.game_logic.update_bullet()
				# Получаем состояние всех клавиш для управление объектом ship
				self.ship.update()
				# Обновляет список прищельцев
				self.aliens.update()
				# Позиция снаряда будет обновляться при каждом проходе цикла while
				self.bullets.update()
				# Удаляет прищельцев, пули в определенных сценариях
				self.game_logic.check_collision()
				# Обновляет изображение на экране и отображает новый экран
			self._update_screen()
			# Задерживает выполнение программы что бы частота кадров соответсвовала заданному значению
			self.clock.tick(60)


	def flash_damage(self):
		# Эффект вспышки урона
		if self.flash_alpha > 0:
		# Создаем красный холст на весь экран
			flash_surf = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
			flash_surf.fill((255, 0, 0, self.flash_alpha))
			self.screen.blit(flash_surf, (0, 0))

		# Уменьшаем прозрачность для следующего кадра (скорость затухания)
		self.flash_alpha -= 5


	def update_space(self):
		self.bg_y += self.bg_speed
		if self.bg_y >= self.setting.screen_height:
			self.bg_y -= self.setting.screen_height
		self.screen.blit(self.bg_image, (0, self.bg_y))
		self.screen.blit(self.bg_image, (0, self.bg_y - self.setting.screen_height))


	def _update_screen(self):
		"""Обновляет изображение на экране и отображает новый экран"""
		self.update_space()
		if 	self.start_game:
			self.exp.prep_image()
			self.ship.stamina_bar()
			self.ship.blitme()
			self.ship.health_bar()
			self.ship.aim()
			for bullet in self.bullets.sprites():
				bullet.draw_bullet()
			self.aliens.draw(self.screen)
			self.exp.draw_experience()
			self.flash_damage()
			self.lose_game.losegame()
		else:
			self.but.draw_button()
		pygame.display.flip()


if __name__ == '__main__':
	# Создание экземпляра и запуск игры.
	ai = AlienInvasion()
	ai.run_game()

