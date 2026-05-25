import pygame
import sys


class EventHandler():

	def __init__(self, ai_game):
		self.ai_game = ai_game

	def check_events(self):
		"""Отслеживание событий клавиатуры и мыши"""
		for event in pygame.event.get():
			# Если пользователь нажал крест то выход из программы
			if event.type == pygame.QUIT:
				sys.exit()
			# Пауза
			elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
				if self.ai_game.start_game and not self.ai_game.lose_game and not self.ai_game.win_game:
					self.ai_game.paused = not self.ai_game.paused

				if self.ai_game.paused:
				# На паузе - приглушаем/останавливаем
					pygame.mixer.pause()  # Ставит ВСЕ звуки на паузу
				else:
					# Выход из паузы - возобновляем
					pygame.mixer.unpause()

			# Ввод имени
			if self.ai_game.show_name_input:
				if event.type == pygame.KEYDOWN:
					if event.key == pygame.K_RETURN: # Enter - завершить ввод
						if self.ai_game.settings.player_name.strip(): # Если имя не пустое
							self.ai_game.show_name_input = False
					elif event.key == pygame.K_BACKSPACE:
						self.ai_game.settings.player_name = self.ai_game.settings.player_name[:-1]
					else:
						# Добавляем только печатные символы
						if len(self.ai_game.settings.player_name) < 15: # Ограничение длины
							self.ai_game.settings.player_name += event.unicode
				

			else:
				# Нажатие мыши
				if event.type == pygame.MOUSEBUTTONDOWN:
					self.handle_mouse_down(event)

				# Клавиша нажата
				elif event.type == pygame.KEYDOWN:
					if event.key == pygame.K_RIGHT:
						self.ai_game.ship.moving_right = True
					elif event.key == pygame.K_LEFT:
						self.ai_game.ship.moving_left = True
					elif event.key == pygame.K_UP:
						self.ai_game.ship.moving_up = True
					elif event.key == pygame.K_DOWN:
						self.ai_game.ship.moving_down = True
					# Выстрелы
					elif event.key == pygame.K_SPACE:
						self.ai_game.fire_bullet = True

    			# Клавиша отпущена
				elif event.type == pygame.KEYUP:
					if event.key == pygame.K_RIGHT:
						self.ai_game.ship.moving_right = False
					elif event.key == pygame.K_LEFT:
						self.ai_game.ship.moving_left = False
					elif event.key == pygame.K_UP:
						self.ai_game.ship.moving_up = False
					elif event.key == pygame.K_DOWN:
						self.ai_game.ship.moving_down = False
					elif event.key == pygame.K_SPACE:
						self.ai_game.fire_bullet = False


	def handle_mouse_down(self, event):
		"""Вспомогательный метод для обработки кликов"""
		if event.button != 1:
			return
		# Пауза
		if self.ai_game.paused:
			if self.ai_game.button_resume.rect.collidepoint(event.pos):
				self.ai_game.paused = False
			elif self.ai_game.button_menu_pause.rect.collidepoint(event.pos):
				self.ai_game.paused = False
				self.ai_game.start_game = False
				self.ai_game.lose_game = False
				self.ai_game.win_game = False
				self.ai_game.boss_time = False
				self.ai_game.game_end.reset_game()
				self.ai_game.game_sounds.play_background_music("title_music", -1)
			return
		# Если в главном меню
		if not self.ai_game.start_game and not self.ai_game.lose_game and not self.ai_game.win_game and not self.ai_game.settings_game and not self.ai_game.show_records:
			if self.ai_game.button_start.rect.collidepoint(event.pos):
				self.ai_game.game_sounds.play_background_music("wave_music", -1)
				self.ai_game.start_game = True
			# Настройки
			elif self.ai_game.button_settings.rect.collidepoint(event.pos):
				self.ai_game.settings_game = True
			# Рекорды
			elif self.ai_game.button_records.rect.collidepoint(event.pos):
				self.ai_game.show_records = True

		elif self.ai_game.show_records:
			if self.ai_game.button_menu_records.rect.collidepoint(event.pos):
				self.ai_game.show_records = False


		# Меню настроек
		elif self.ai_game.settings_game:
			if self.ai_game.button_easy.rect.collidepoint(event.pos):
				self.ai_game.difficulty_game = 1
				self.ai_game.game_logic.difficulty_update()
			elif self.ai_game.button_normal.rect.collidepoint(event.pos):
				self.ai_game.difficulty_game = 2
				self.ai_game.game_logic.difficulty_update()
			elif self.ai_game.button_hard.rect.collidepoint(event.pos):
				self.ai_game.difficulty_game = 3
				self.ai_game.game_logic.difficulty_update()
			elif self.ai_game.button_menu_settings.rect.collidepoint(event.pos):
				self.ai_game.settings_game = False
			elif self.ai_game.button_change_name.rect.collidepoint(event.pos):
				self.ai_game.show_name_input = True

		# Если игра окончена (победа или поражение)
		elif self.ai_game.lose_game or self.ai_game.win_game:
			if self.ai_game.button_menu_end_game.rect.collidepoint(event.pos):
				self.ai_game.lose_game = False
				self.ai_game.win_game = False
				self.ai_game.game_end.reset_game()
				if self.ai_game.game_end.song % 2 == 0:
					self.ai_game.game_sounds.stop_sound("game_lose1")
				else:
					self.ai_game.game_sounds.stop_sound("game_lose2")
				self.ai_game.game_sounds.play_background_music("title_music", -1)

			elif self.ai_game.button_retry.rect.collidepoint(event.pos):
				self.ai_game.lose_game = False
				self.ai_game.win_game = False
				self.ai_game.start_game = True
				self.ai_game.game_end.reset_game()
				if self.ai_game.game_end.song % 2 == 0:
					self.ai_game.game_sounds.stop_sound("game_lose1")
				else:
					self.ai_game.game_sounds.stop_sound("game_lose2")
				self.ai_game.game_sounds.play_background_music("wave_music", -1)
