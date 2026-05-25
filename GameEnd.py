import json
import pygame
from pathlib import Path


class GameEnd():
	"""События после проигрыша"""

	def __init__(self, ai_game):
		self.ai_game = ai_game
		self.win_start_time = 0
		self.song = 0
		self.win_data = (0,0,0)


	def get_scores_path(self):
		"""Возвращает путь к файлу рекордов в скрытой папке AppData"""
		# AppData/Local/AlienInvasion
		appdata_path = Path.home() / "AppData" / "Local" / "AlienInvasion"
		appdata_path.mkdir(parents=True, exist_ok=True)
		return str(appdata_path / "high_scores.json")

	def save_high_score(self, name, score, difficulty):
		filename = self.get_scores_path()

		# Загрузка существующих рекордов
		try:
			with open(filename, 'r', encoding="utf-8") as f:
				encoded = f.read()
				scores = self.ai_game.game_logic.decode_scores(encoded)
				if not isinstance(scores, list):
					scores = []
		except (FileNotFoundError, json.JSONDecodeError):
			scores = []

		# Переводим число сложности в текст
		diff_names = {1: "Easy", 2: "Normal", 3: "Hard"}
		diff_text = diff_names.get(difficulty, "Easy")

		player_name_clean = name.strip()

		# Ищем, есть ли уже запись с таким же именем и такой же сложностью
		record_exists = False
		for entry in scores:
			if entry['name'] == player_name_clean and entry['diff'] == diff_text:
				record_exists = True
				# Если новый результат лучше старого - обновляем его
				if score > entry['score']:
					entry['score'] = score
				break # Нашли нужную запись, выходим из цикла

		if not record_exists:
			# Создаем новую запись для текущей сессии
			new_entry = {
				'name': name.strip(),
				'score': score,
				'diff': diff_text
			}
			# добавляем запись в общий список
			scores.append(new_entry)

		# Сохраняем обратно в файл
		with open(filename, 'w', encoding='utf-8') as f:
			f.write(self.ai_game.game_logic.encode_scores(scores))
		
	def reset_game(self):
		# Сброс игры
		self.save_high_score(self.ai_game.settings.player_name, self.ai_game.settings.amount, self.ai_game.difficulty_game)

		self.ai_game.bullets.empty()
		self.ai_game.aliens.empty()
		self.ai_game.explosions.empty()
		self.ai_game.bullets_boss.empty()

		self.ai_game.settings.amount = 0
		self.ai_game.experience.prep_image()

		self.ai_game.settings.aliens_left = self.ai_game.settings.aliens_waves
		self.ai_game.settings.aliens_kill = 0
		self.ai_game.last_alien_spawn = pygame.time.get_ticks()
		self.ai_game.settings.spawn_delay = self.ai_game.settings.initial_spawn_delay
		
		self.ai_game.ship.reset_ship()
		self.ai_game.boss_game.reset_boss()
		self.ai_game.flash_alpha = 0
		self.ai_game.buff_spawn_count = 0
		self.ai_game.last_buff_spawn_time = pygame.time.get_ticks()


	def win_or_lose(self):

		if self.ai_game.ship.health <= 0:
			self.win_data = (self.ai_game.settings.amount, 0 , self.ai_game.settings.amount)

			self.ai_game.start_game = False
			self.ai_game.boss_time = False
			self.ai_game.lose_game = True
			self.ai_game.win_game = False

			self.ai_game.game_sounds.stop_background_music()
			self.song += 1
			if self.song % 2 == 0:
				self.ai_game.game_sounds.play_sound("game_lose1")
			else:
				self.ai_game.game_sounds.play_sound("game_lose2")
			return

		if self.ai_game.settings.aliens_kill >= self.ai_game.settings.aliens_waves:

			if not self.ai_game.boss_time:
				self.ai_game.boss_time = True

				self.ai_game.game_sounds.stop_background_music()
				self.ai_game.game_sounds.play_sound("spawn_boss")

			if self.ai_game.boss_game.health <= 0:
				# бонус за победу
				old = self.ai_game.settings.amount
				bonus = int(old * {"Easy": 0.2, "Normal": 0.3, "Hard": 0.5}[self.ai_game.boss_game.complexity])

				self.ai_game.settings.amount += bonus
				self.ai_game.experience.prep_image()
				self.win_data = (old, bonus, self.ai_game.settings.amount)

				self.ai_game.game_sounds.stop_background_music()
				self.ai_game.game_sounds.play_background_music("game_win")

				self.ai_game.win_game = True
				self.ai_game.lose_game = False
				self.ai_game.start_game = False
				self.ai_game.boss_time = False
			

