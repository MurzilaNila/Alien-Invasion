import json
import pygame

class GameEnd():
	"""События после проигрыша"""

	def __init__(self, ai_game):
		self.ai_game = ai_game
		self.win_start_time = 0

	def save_high_score(self, name, score, difficulty):
		filename = 'high_scores.json'

		# Загрузка существующих рекордов
		try:
			with open(filename, 'r', encoding="utf-8") as f:
				scores = json.load(f)
		except (FileNotFoundError, json.JSONDecodeError):
			scores = {}

		# Переводим число сложности в текст
		diff_names = {1: "Easy", 2: "Normal", 3: "Hard"}
		diff_text = diff_names.get(difficulty, "Normal")

		# Проверяем существующего игрока
		if name in scores:
			if score > scores[name]['score']:
				scores[name] = {'score': score, 'diff': diff_text}
		else:
			scores[name] = {'score': score, 'diff': diff_text}

		# Сохраняем обратно в файл
		with open(filename, 'w', encoding='utf-8') as f:
			json.dump(scores, f)
		
	def reset_game(self):
		self.save_high_score(self.ai_game.settings.player_name, self.ai_game.settings.amount, self.ai_game.difficulty_game)
		self.ai_game.start_game = False
		self.ai_game.not_damage_boss = True
		self.ai_game.boss_rage = False
		self.ai_game.boss_time = False

		self.ai_game.bullets.empty()
		self.ai_game.aliens.empty()
		self.ai_game.explosions.empty()

		self.ai_game.settings.amount = 0
		self.ai_game.experience.prep_image()

		self.ai_game.settings.aliens_left = self.ai_game.settings.aliens_waves
		self.ai_game.settings.aliens_kill = 0
		self.ai_game.last_alien_spawn = pygame.time.get_ticks()
		self.ai_game.settings.spawn_delay = self.ai_game.settings.initial_spawn_delay
		
		self.ai_game.ship.reset_ship()
		self.ai_game.boss_game.reset_boss()
		self.ai_game.flash_alpha = 0


	def win_or_lose(self):
		if self.ai_game.settings.aliens_kill >= self.ai_game.settings.aliens_waves:
			if not self.ai_game.boss_time:
				self.ai_game.boss_time = True
				self.ai_game.not_damage_boss = True

			if self.ai_game.boss_game.health <= 0:
				self.ai_game.win_game = True
				self.ai_game.lose_game = False
				self.reset_game()
			elif self.ai_game.ship.health <= 0:
				self.ai_game.lose_game = True
				self.ai_game.win_game = False
				self.reset_game()

		elif self.ai_game.ship.health <= 0:
			self.ai_game.lose_game = True
			self.ai_game.win_game = False
			self.reset_game()
			

