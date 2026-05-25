import pygame
from settings import Settings as Sett
from ship import Ship
from graphics import Experience as exp
from graphics import Button as but
from GameEnd import GameEnd as LG
from game_logic import GameLogic as GL
from check_events import EventHandler as EH
from graphics import Explosion
from graphics import Title
from graphics import ScoreBoard
from boss_data import Boss
from graphics import ScreenShake
from game_sounds import GameSounds


class AlienInvasion:
	"""Класс для управления ресурсами и поведением игры."""

	def __init__(self):
		"""Инициализирует игру и создает игровые ресурсы."""
		pygame.init()

		# Композиции классов
		self.settings = Sett()
		self.game_logic = GL(self)

		# Создает игровой экран с разрешением указанным в классе Setting
		self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
		self.display_surface = pygame.Surface((self.settings.screen_width, self.settings.screen_height))
		# Устанавливает название окна в левом верхнем углу
		pygame.display.set_caption('Alien Invasion')

		# Загрузка игрового фона, скорость и начальные координаты
		self.bg_image = pygame.image.load(self.game_logic.resource_path('images/screen_game.png')).convert()
		self.bg_image = pygame.transform.scale(self.bg_image, (self.settings.screen_width, self.settings.screen_height))
		self.bg_speed = 2.5
		self.bg_y = 0

		# Композиции классов
		self.game_sounds = GameSounds(self)
		self.eventhandler = EH(self)
		self.ship = Ship(self)
		self.experience = exp(self)
		self.game_end = LG(self)
		self.score_board = ScoreBoard(self)
		self.boss_game = Boss(self)
		self.shake = ScreenShake(self)

		# Композиции класса Button
		self.button_start = but(self, 'START')

		self.button_records = but(self, 'RECORDS')
		self.button_records.rect.top = self.button_start.rect.bottom + 20
		
		self.button_menu_records = but(self, "MENU")
		self.button_menu_records.rect.midbottom = (self.screen.get_rect().centerx, self.settings.screen_height - 50)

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

		self.button_menu_settings = but(self, 'MENU')
		self.button_menu_settings.rect.y -= self.button_menu_settings.rect.height + 20

		self.button_menu_end_game = but(self, 'MENU')

		self.button_retry = but(self, 'RETRY')
		self.button_retry.rect.top = self.button_menu_end_game.rect.bottom + 20

		self.button_pause = but(self, 'PAUSE')
		self.button_pause.rect.top = 10
		self.button_pause.rect.right = self.settings.screen_width - 10

		self.button_resume = but(self, 'RESUME')

		self.button_menu_pause = but(self, 'MENU')


		# Композиция класса Title
		self.game_lose_title = Title(self, "LOSE", (255, 0, 0), 300, 150)
		self.game_name = Title(self, "ALIEN INVASION", (255, 248, 231), 200, 150)
		self.game_win_title = Title(self, "WIN", (0, 255, 0), 200, 150)
		self.draw_name = Title(self, "Enter yout Nickname:", (255, 255, 255), 100, 150)
		self.game_end_record = Title(self, "RECORD: ", (255, 215, 0), 50, 20, 20)


		# Состояние игры
		self.start_game = False
		self.lose_game = False
		self.win_game = False
		self.settings_game = False
		self.show_name_input = True
		self.show_records = False
		self.fire_bullet = False
		self.boss_time = False
		self.paused = False
		self.difficulty_game = 1


		# Время последнего спавна прищельца
		self.last_alien_spawn = pygame.time.get_ticks()

		# Группа хранения всех летящих снарядов
		self.bullets = pygame.sprite.Group()
		# Группа хранения все прищельцев
		self.aliens = pygame.sprite.Group()
		# Группа для хранения взрывов
		self.explosions = pygame.sprite.Group()
		# Группа для хранения пуль босса
		self.bullets_boss = pygame.sprite.Group()
		# Группа для баффов и переменные для контроля их появления
		self.buffs = pygame.sprite.Group()
		self.buff_spawn_count = 0
		self.last_buff_spawn_time = pygame.time.get_ticks()

		# Создает экземляр часов для одинаковой скорости на разных пк
		self.clock = pygame.time.Clock()

		# Взрыв для оптимизации
		Explosion._load_frames(self)

		# Флеш при уроне игроку
		self.flash_surf = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
		self.flash_surf.fill((255, 0, 0))
		self.flash_surf.set_alpha(0)
		self.flash_alpha = 0

		# Настройка музыки
		self.game_sounds.play_background_music("title_music", -1)

		# Настройка шрифтов
		# Пауза
		self.font = pygame.font.Font(self.game_logic.resource_path("fonts/DejaVuSans.ttf"), 80)
		self.paused_text = self.font.render("PAUSED", True, (255, 255, 255))
		self.pause_indicator = pygame.font.SysFont(None, 20).render("Press ESC to pause", True, (150, 150, 150))
		# Очки
		self.font_small = pygame.font.SysFont(None, 30)
		self.font_big = pygame.font.Font(self.game_logic.resource_path("fonts/DejaVuSans.ttf"), 36)


	def run_game(self):
		"""Запуск основного цикла игры."""
		while True:
			# Отслеживание событий клавиатуры и мыши
			self.eventhandler.check_events()
			if 	self.start_game and not self.paused:
				# Получаем состояцние всех клавиш для управление объектом ship
				self.ship.update()
				# Обновляет список прищельцев
				self.aliens.update()
				# Проверяет условия выстрела и стреляет
				if self.fire_bullet:
					self.game_logic.fire_bullet()
				# Позиция снаряда будет обновляться при каждом проходе цикла while
				self.bullets.update()
				# Обновляет список взрывов
				self.explosions.update()
				# Начало босс файта
				self.boss_fight()
				# Удаляет прищельцев, пули в определенных сценариях
				self.game_logic.check_collision()
			# Обновляет изображение на экране и отображает новый экран
			self._update_screen()
			# Задерживает выполнение программы что бы частота кадров соответсвовала заданному значению
			self.clock.tick(60)

	def draw_pause_screen(self, surface):
		"""Отрисовка экрана паузы"""
		# Полупрозрачная затемненная поверхность
		pause_overlay = pygame.Surface((self.settings.screen_width, self.settings.screen_height))
		pause_overlay.set_alpha(180)
		pause_overlay.fill((0, 0, 0))
		surface.blit(pause_overlay, (0, 0))

		# Текст "PAUSED"
		text_rect = self.paused_text.get_rect(center=(self.settings.screen_width/2, self.settings.screen_height/2 - 100))
		surface.blit(self.paused_text, text_rect)

		# Кнопки паузы
		self.button_resume.rect.center = (self.settings.screen_width/2, self.settings.screen_height/2)
		self.button_menu_pause.rect.center = (self.settings.screen_width/2, self.settings.screen_height/2 + 70)

		mouse_pos = pygame.mouse.get_pos()
		self.button_resume.check_hover(mouse_pos)
		self.button_menu_pause.check_hover(mouse_pos)
		self.button_resume.draw_button_on_surface(surface)
		self.button_menu_pause.draw_button_on_surface(surface)

	def boss_fight(self):
		"""Только игровая логика босса (без отрисовки)"""
		if not self.boss_time:
			# Спавн пришельцев до босса
			self.game_logic.spawn_alien()
		elif self.boss_time:
			# Логика во время босса
			if self.boss_game.state == "SUMMON_ALIEN":
				self.game_logic.spawn_alien()

			if self.boss_game.complexity == "Hard":
				self.game_logic.spawn_buff()
				self.buffs.update()  # ← Двигаем баффы

			self.bullets_boss.update()  # ← Двигаем пули босса
			self.boss_game.update_position_boss()  # ← Двигаем босса

	def flash_damage(self, surface):
		""" Эффект вспышки урона """
		if self.flash_alpha > 0:
			self.flash_alpha -= 5
			self.flash_surf.set_alpha(self.flash_alpha)
			self.display_surface.blit(self.flash_surf, (0, 0))

	def update_space_on_surface(self):
		""" Логика движения игрового фона"""
		if not self.paused:
			self.bg_y += self.bg_speed
		if self.start_game and not self.paused:
			self.bg_y += self.bg_speed
		if self.bg_y >= self.settings.screen_height:
			self.bg_y -= self.settings.screen_height

		self.display_surface.blit(self.bg_image, (0, self.bg_y))
		self.display_surface.blit(self.bg_image, (0, self.bg_y - self.settings.screen_height))

	def draw_end_screen_on_surface(self, surface, title_obj):
		"""Метод отрисовки финала"""
		title_obj.title_text(surface)
		width = self.settings.screen_width - self.settings.screen_width + 20

		y = 0
		old, bonus, total = self.game_end.win_data

		surface.blit(self.font_small.render(f"Score: {old}", True, (200, 200, 200)), (width, y+70))
		surface.blit(self.font_small.render(F"Bonus: +{bonus}", True, (0, 255, 0)), (width, y+100))
		surface.blit(self.font_big.render(f"Result: {total} ★", True, (255, 215, 0)), (width, y+130))

		self.button_menu_end_game.draw_button_on_surface(surface)
		self.button_retry.draw_button_on_surface(surface)

	def in_setting_on_surface(self, surface):
		"""Меню настроек"""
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

		# Ввод имени игрока
		if self.show_name_input:
			self.draw_name.draw_name_input()

		else:
			self.update_space_on_surface()
			# Игра начата
			if 	self.start_game:
				self.ship.stamina_bar_on_surface(self.display_surface)
				self.ship.blitme_on_surface(self.display_surface)
				self.ship.health_bar_on_surface(self.display_surface)
				self.ship.aim_on_surface(self.display_surface)

				# for bullet in self.bullets.sprites():
				# 	bullet.draw_bullet_on_surface(self.display_surface)
				self.bullets.draw(self.display_surface)
				self.aliens.draw(self.display_surface)
				self.explosions.draw(self.display_surface)
				self.experience.draw_experience_on_surface(self.display_surface)
				self.flash_damage(self.display_surface)
				self.game_end.win_or_lose()

				# Время босса
				if self.boss_time:
					self.boss_game.health_boss_bar_on_surface(self.display_surface)
					self.boss_game.blitme_boss_on_surface(self.display_surface)
					self.boss_game.draw_shield(self.display_surface)
					self.bullets_boss.draw(self.display_surface)
					self.buffs.draw(self.display_surface)
				# Пауза
				if self.paused:
					self.draw_pause_screen(self.display_surface)
				if not self.paused:
					self.display_surface.blit(self.pause_indicator, (10, 10))

			# Поражение или победа
			elif self.lose_game or self.win_game:
				self.button_menu_end_game.check_hover(mouse_pos)
				self.button_retry.check_hover(mouse_pos)
				self.game_end_record.title_text(self.display_surface)
				self.draw_end_screen_on_surface(self.display_surface, self.game_lose_title if self.lose_game else self.game_win_title)

			# Настройки
			elif self.settings_game:
				self.in_setting_on_surface(self.display_surface)

			# Рекорды
			elif self.show_records:
				self.button_menu_records.check_hover(mouse_pos)
				self.button_menu_records.draw_button_on_surface(self.display_surface)
				self.score_board.draw_top_15_on_surface(self.display_surface)

			else:
				# Главное меню
				self.game_name.title_text(self.display_surface)
				for button in [self.button_start, self.button_records, self.button_settings]:
					button.check_hover(mouse_pos)
					button.draw_button_on_surface(self.display_surface)

			self.screen.blit(self.display_surface, (off_x, off_y))

		pygame.display.flip()


if __name__ == '__main__':
	# Создание экземпляра и запуск игры.
	ai = AlienInvasion()
	ai.run_game()

