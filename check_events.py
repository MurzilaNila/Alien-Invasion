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

			# Нажатие мыши
			elif event.type == pygame.MOUSEBUTTONDOWN:
				if event.button == 1:
					if self.ai_game.but.rect.collidepoint(event.pos):
						self.ai_game.start_game = True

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
					self.ai_game.game_logic.fire_bullet()
				# Выход через esc
				elif event.key == pygame.K_ESCAPE:
					sys.exit()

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