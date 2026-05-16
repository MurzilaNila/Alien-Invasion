import pygame
from settings import Settings as Sett
from ship import Ship
from graphics import Experience as exp
from graphics import Button as but
from GameEnd import GameEnd as LG
from game_logic import GameLogic as GL
from check_events import EventHandler as EH
from graphics import Explosion
from graphics import EndGameTitle
from graphics import ScoreBoard
from boss_data import Boss
from graphics import ScreenShake


class AlienInvasion:
	"""Класс для управления ресурсами и поведением игры."""

	def __init__(self):
		"""Инициализирует игру и создает игровые ресурсы."""
		pygame.init()

		# Композиция класса Settings
		self.settings = Sett()

		# Создает игровой экран с разрешением указанным в классе Setting
		self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
		self.display_surface = pygame.Surface((self.settings.screen_width, self.settings.screen_height))
		# Устанавливает название окна в левом верхнем углу
		pygame.display.set_caption('Alien Invasion')

		# Загрузка игрового фона, скорость и начальные координаты
		self.bg_image = pygame.image.load('images/screen_game.png').convert()
		self.bg_image = pygame.transform.scale(self.bg_image, (self.settings.screen_width, self.settings.screen_height))
		self.bg_speed = 2.5
		self.bg_y = 0

		# Композиции класса Button
		self.button_start = but(self, 'START')
		self.button_records = but(self, 'RECORDS')
		self.button_records.rect.top = self.button_start.rect.bottom + 20
		self.button_settings = but(self, "SETTINGS")
		self.button_settings.rect.top = self.button_records.rect.bottom + 20
		self.button_change_name = but(self, "NICKNAME")
		self.button_easy = but(self, "EASY")
		self.button_easy.rect.top = self.button_change_name.rect.bottom + 20
		self.button_easy.rect.x -= self.button_easy.rect.width + 20
		self.button_normal = but(self, "NORMAL")
		self.button_normal.rect.top = self.button_change_name.rect.bottom + 20
		self.button_hard = but(self, "HARD")
		self.button_hard.rect.top = self.button_change_name.rect.bottom + 20
		self.button_hard.rect.x += self.button_hard.rect.width + 20
		self.button_menu_end_game = but(self, 'MENU')
		self.button_menu_settings = but(self, 'MENU')
		self.button_menu_settings.rect.y -= self.button_menu_settings.rect.height + 20
		self.button_menu_records = but(self, "MENU")
		self.button_menu_records.rect.midbottom = (self.screen.get_rect().centerx, self.settings.screen_height - 50)
		self.button_retry = but(self, 'RETRY')
		self.button_retry.rect.top = self.button_menu_end_game.rect.bottom + 20


		# Композиция класса EventHandler
		self.eventhandler = EH(self)
		# Композиция класса Ship
		self.ship = Ship(self)
		# Композиция класса Experience
		self.experience = exp(self)
		# Композиция класса GameLogic
		self.game_logic = GL(self)
		# Композиция класса LoseGame
		self.game_end = LG(self)
		self.score_board = ScoreBoard(self)

		self.boss_game = Boss(self)

		self.shake = ScreenShake(self)

		self.game_lose_title = EndGameTitle(self, "LOSE", (255, 0, 0), 300, 150)
		self.game_name = EndGameTitle(self, "ALIEN INVASION", (255, 248, 231), 200, 150)
		self.game_win_title = EndGameTitle(self, "WIN", (0, 255, 0), 200, 150)
		self.draw_name = EndGameTitle(self, "Enter yout Nickname:", (255, 255, 255), 100, 150)


		# Состояние игры
		self.start_game = False

		self.lose_game = False

		self.win_game = False

		self.settings_game = False

		self.show_name_input = True

		self.show_records = False

		self.fire_bullet = False

		self.boss_time = False

		self.not_damage_boss = True # Флаг: нет урона боссу

		self.boss_rage = False

		self.difficulty_game = 1


		# Флеш при уроне игроку
		self.flash_alpha = 1
		# Время последнего спавна прищельца
		self.last_alien_spawn = pygame.time.get_ticks()

		# Группа хранения всех летящих снарядов
		self.bullets = pygame.sprite.Group()
		# Группа хранения все прищельцев
		self.aliens = pygame.sprite.Group()
		# Группа для хранения взрывов
		self.explosions = pygame.sprite.Group()

		# Создает экземляр часов для одинаковой скорости на разных пк
		self.clock = pygame.time.Clock()

		# Взрыв для оптимизации
		Explosion._load_frames()

		self.flash_surf = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)


	def run_game(self):
		"""Запуск основного цикла игры."""
		while True:
			# Отслеживание событий клавиатуры и мыши
			self.eventhandler.check_events()
			if 	self.start_game:
				# Спавн прищельцев через промежуток
				self.game_logic.spawn_alien()
				# Обновление состояние пуль
				# self.game_logic.update_bullet()
				# Получаем состояние всех клавиш для управление объектом ship
				self.ship.update()
				# Обновляет список прищельцев
				self.aliens.update()
				# Проверяет условия выстрела и стреляет
				self.game_logic.fire_bullet()
				# Позиция снаряда будет обновляться при каждом проходе цикла while
				self.bullets.update()
				self.explosions.update()
				# Удаляет прищельцев, пули в определенных сценариях
				self.game_logic.check_collision()
				# Обновляет изображение на экране и отображает новый экран
			self._update_screen()
			# Задерживает выполнение программы что бы частота кадров соответсвовала заданному значению
			self.clock.tick(60)


	def flash_damage(self, surface):
		# Эффект вспышки урона
		if self.flash_alpha > 0:
		# Создаем красный холст на весь экран
			self.flash_surf.fill((255, 0, 0, self.flash_alpha))
			surface.blit(self.flash_surf, (0, 0))
		# Уменьшаем прозрачность для следующего кадра (скорость затухания)
		self.flash_alpha -= 5


	def update_space_on_surface(self):
		self.bg_y += self.bg_speed
		if self.start_game:
			self.bg_y += self.bg_speed
			if self.bg_y >= self.settings.screen_height:
				self.bg_y -= self.settings.screen_height
				
		self.display_surface.blit(self.bg_image, (0, self.bg_y))
		self.display_surface.blit(self.bg_image, (0, self.bg_y - self.settings.screen_height))


	def draw_end_screen_on_surface(self, surface, title_obj):
		"""Метод отрисовки финала"""
		title_obj.title_text(surface)
		self.button_menu_end_game.draw_button_on_surface(surface)
		self.button_retry.draw_button_on_surface(surface)

	def in_setting_on_surface(self, surface):
		mouse_pos = pygame.mouse.get_pos()
		self.button_easy.is_active = (self.difficulty_game == 1)
		self.button_normal.is_active = (self.difficulty_game == 2)
		self.button_hard.is_active = (self.difficulty_game == 3)
		diff_buttons = [self.button_easy, self.button_normal, self.button_hard, self.button_change_name, self.button_menu_settings]
		for btn in diff_buttons:
			btn.check_hover(mouse_pos)
			btn.draw_button_on_surface(surface)


	def _update_screen(self):
		"""Обновляет изображение на экране и отображает новый экран"""
		mouse_pos = pygame.mouse.get_pos()
		off_x, off_y = self.shake.get_shake_offset()
		# temp_surface = pygame.Surface(self.screen.get_size())

		if self.show_name_input:
			self.draw_name.draw_name_input()
		else:
			self.update_space_on_surface()
			if 	self.start_game:
				self.ship.stamina_bar_on_surface(self.display_surface)
				self.ship.blitme_on_surface(self.display_surface)
				self.ship.health_bar_on_surface(self.display_surface)
				self.ship.aim_on_surface(self.display_surface)
				for bullet in self.bullets.sprites():
					bullet.draw_bullet_on_surface(self.display_surface)
				self.aliens.draw(self.display_surface)
				self.explosions.draw(self.display_surface)
				self.experience.draw_experience_on_surface(self.display_surface)
				self.flash_damage(self.display_surface)
				self.game_end.win_or_lose()
				if self.boss_time:
					self.boss_game.health_boss_bar_on_surface(self.display_surface)
					self.boss_game.blitme_boss_on_surface(self.display_surface)
					self.boss_game.update_position_boss()
			elif self.lose_game or self.win_game:
				self.button_menu_end_game.check_hover(mouse_pos)
				self.button_retry.check_hover(mouse_pos)
				self.draw_end_screen_on_surface(self.display_surface, self.game_lose_title if self.lose_game else self.game_win_title)
			elif self.settings_game:
				self.in_setting_on_surface(self.display_surface)
			elif self.show_records:
				self.button_menu_records.check_hover(mouse_pos)
				self.button_menu_records.draw_button_on_surface(self.display_surface)
				self.score_board.draw_top_15_on_surface(self.display_surface)
			else:
				self.game_name.title_text(self.display_surface)
				for button in [self.button_start, self.button_records, self.button_settings]:
					button.check_hover(mouse_pos)
					button.draw_button_on_surface(self.display_surface)

			self.screen.fill((0, 0, 0))
			self.screen.blit(self.display_surface, (off_x, off_y))

		pygame.display.flip()


if __name__ == '__main__':
	# Создание экземпляра и запуск игры.
	ai = AlienInvasion()
	ai.run_game()

