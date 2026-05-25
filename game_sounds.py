import pygame


class GameSounds:
	def __init__(self, ai_game):
		pygame.mixer.init()
		# Увеличивает максимальное количество одновременных звуков
		pygame.mixer.set_num_channels(32)
		# загрузка песен ogg
		self.title_music = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/title_music.ogg"))
		self.wave_music = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/wave_music.ogg"))
		self.boss_fight_music = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/boss_fight_music.ogg"))
		self.spawn_boss = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/spawn_boss.ogg"))
		self.game_lose1 = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/game_lose1.ogg"))
		self.game_lose2 = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/game_lose2.ogg"))
		self.game_win = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/game_win.ogg"))
		self.kvadrober = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/kvadrober.ogg"))
		self.buff_up = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/buff_up.ogg"))
		self.buff_down = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/buff_down.ogg"))

		# Загрузка песен wav
		self.shot_sound = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/shot_sound.wav"))
		self.explosion = pygame.mixer.Sound(ai_game.game_logic.resource_path("sounds/explosion.wav"))

		self.current_background = None
		# Установка громкости

		# Нормальная громкость
		self.title_music.set_volume(1.0)
		self.wave_music.set_volume(0.5)
		self.boss_fight_music.set_volume(0.5)
		self.game_lose1.set_volume(1.0)
		self.game_lose2.set_volume(1.0)

		# Громче остальных
		self.kvadrober.set_volume(1.0)
		self.spawn_boss.set_volume(1.0)
		self.buff_up.set_volume(0.5)
		self.buff_down.set_volume(0.5)
		self.game_win.set_volume(1.0)

		# Тише остальных
		self.shot_sound.set_volume(0.2)
		self.explosion.set_volume(1.0)


	def play_sound(self, sound_name, loops=0):
		"""
		loops=0 - один раз
		loops=-1 - бесконечно
		"""
		sound = getattr(self, sound_name, None)
		if sound:
			sound.play(loops=loops)

	def stop_sound(self, sound_name):
		sound = getattr(self, sound_name, None)
		if sound:
			sound.stop()

	def play_background_music(self, sound_name, loops=-1):
		"""Воспроизводит фоновую музыку, останавливая предыдущую"""
		if self.current_background:
			self.stop_sound(self.current_background)
		self.play_sound(sound_name, loops=loops)
		self.current_background = sound_name

	def stop_background_music(self):
		"""Останавливает текущую фоновую музыку"""
		if self.current_background:
			self.stop_sound(self.current_background)
			self.current_background = None