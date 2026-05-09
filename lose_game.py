from ship import Ship
import pygame

class LoseGame():

	def __init__(self, ai_game):
		self.ai_game = ai_game
		
	def losegame(self):
		if self.ai_game.ship.health <= 0:
			self.ai_game.start_game = False
			self.ai_game.bullets.empty()
			self.ai_game.aliens.empty()
			self.ai_game.exp.amount = 0
			self.ai_game.last_alien_spawn = pygame.time.get_ticks()
			self.ai_game.setting.spawn_delay = self.ai_game.setting.initial_spawn_delay
			self.ai_game.ship = Ship(self.ai_game)
			self.ai_game.flash_alpha = 0