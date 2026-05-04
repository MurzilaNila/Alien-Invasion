import sys
import pygame
from settings import Setting as Sett
from ship import Ship
from bullet import Bullet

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

		# Передает атрибуты экземляра Ship в ship
		self.ship = Ship(self)

		# Группа хранения всех летящих снарядов
		self.bullets = pygame.sprite.Group() #

		# Создает экземляр часов для одинаковой скорости на разных пк
		self.clock = pygame.time.Clock()

		# Время перерыва выстрела и время последнего выстрела

	def run_game(self):
		"""Запуск основного цикла игры."""
		while True:
			# Обновление состояние пуль
			self._update_bullet()
			# Отслеживание событий клавиатуры и мыши
			self._check_events()
			# Получаем состояние всех клавиш
			self.ship.update()
			# Позиция снаряда будет обновляться при каждом проходе цикла while
			self.bullets.update()
			# Обновляет изображение на экране и отображает новый экран
			self._update_screen()
			# Задерживает выполнение программы что бы частота кадров соответсвовала заданному значению
			self.clock.tick(60)
	

	def _check_events(self):
		"""Отслеживание событий клавиатуры и мыши"""
		for event in pygame.event.get():
			# Если пользователь нажал крест то выход из программы
			if event.type == pygame.QUIT:
				sys.exit()

			# Клавиша нажата
			elif event.type == pygame.KEYDOWN:
				if event.key == pygame.K_RIGHT:
					self.ship.moving_right = True
				elif event.key == pygame.K_LEFT:
					self.ship.moving_left = True
				elif event.key == pygame.K_UP:
					self.ship.moving_up = True
				elif event.key == pygame.K_DOWN:
					self.ship.moving_down = True
				elif event.key == pygame.K_SPACE:
					if self.current_time - self.setting.last_shot_time > self.setting.shot_dealy:
						self._fire_bullet()
						self.setting.last_shot_time = self.current_time
				elif event.key == pygame.K_ESCAPE:
					sys.exit()
				elif event.key == pygame.K_F11:
					self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
					self.setting.screen_width = self.screen.get_rect().width
					self.setting.screen_height = self.screen.get_rect().height
				elif event.key == pygame.K_F10:
					self.screen = pygame.display.set_mode((1200, 800))

    		# Клавиша отпущена
			elif event.type == pygame.KEYUP:
				if event.key == pygame.K_RIGHT:
					self.ship.moving_right = False
				elif event.key == pygame.K_LEFT:
					self.ship.moving_left = False
				elif event.key == pygame.K_UP:
					self.ship.moving_up = False
				elif event.key == pygame.K_DOWN:
					self.ship.moving_down = False

	def _update_bullet(self):
		# Отслеживает время для перерыва выстрелов
			self.current_time = pygame.time.get_ticks()
		# Удаление невидимых пуль
			for bullet in self.bullets.copy():
				if bullet.rect.bottom <= 0:
					self.bullets.remove(bullet)

	def _fire_bullet(self):
		"""Создание нового снаряда и включение его в группу bullets"""
		if len(self.bullets) < self.setting.bullets_allowed:
			new_bullet = Bullet(self)
			self.bullets.add(new_bullet)

	def _update_screen(self):
		"""Обновляет изображение на экране и отображает новый экран"""
		self.screen.fill(self.setting.bg_color)
		self.ship.blitme()
		for bullet in self.bullets.sprites():
			bullet.draw_bullet()
		pygame.display.flip()



if __name__ == '__main__':
	# Создание экземпляра и запуск игры.
	ai = AlienInvasion()
	ai.run_game()

