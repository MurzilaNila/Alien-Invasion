import pygame
import sys
import os
import base64
import json
from bullet import Bullet
from alien import Alien
import random
from graphics import Explosion
from boss_data import FelixBuff


class GameLogic():

	def __init__(self, ai_game):
		self.ai_game = ai_game
		self.last_bullet_time = 0


	def encode_scores(self, scores):
		"""Прячет данные в base64"""
		json_str = json.dumps(scores, ensure_ascii=False)
		return base64.b64encode(json_str.encode()).decode()

	def decode_scores(self, encoded_str):
		"""Достает данные из base64"""
		try:
			decoded = base64.b64decode(encoded_str).decode()
			data = json.loads(decoded)
			if isinstance(data, list):
				return data
			else:
				return []
		except:
			return []

	def resource_path(self, relative_path):
		"""Получает абсолютный путь к файлу, работает для .exe и для .py"""
		try:
			base_path = sys._MEIPASS
		except Exception:
			base_path = os.path.abspath(".")
		return os.path.join(base_path, relative_path)


	def fire_bullet(self):
		"""Создание нового снаряда и включение его в группу bullets"""
		current_time = pygame.time.get_ticks()
		time_passed = current_time - self.last_bullet_time
		if self.last_bullet_time == 0 or time_passed > self.ai_game.settings.bullet_delay:
			# Во время баффа удваиваем лимит выстрелов, так как стреляем по два за раз
			allowed = self.ai_game.settings.bullets_allowed
			if self.ai_game.ship.buff_active:
				allowed *= 2

			if len(self.ai_game.bullets) < allowed:
				self.ai_game.game_sounds.play_sound("shot_sound")
				if self.ai_game.ship.buff_active:
				# Режим двойного выстрела под баффом
					bullet1 = Bullet(self.ai_game)
					bullet1.rect.centerx = self.ai_game.ship.rect.centerx - 15

					bullet2 = Bullet(self.ai_game)
					bullet2.rect.centerx = self.ai_game.ship.rect.centerx + 15

					self.ai_game.bullets.add(bullet1, bullet2)
				else:
					# Обычный выстрел
					new_bullet = Bullet(self.ai_game)
					self.ai_game.bullets.add(new_bullet)

			self.last_bullet_time = current_time


	def position_alien_spawn(self):
		"""Создает прищельца в случайной позиции над аерхней границей экрана"""
		new_alien = Alien(self.ai_game)
		alien_width = new_alien.rect.width

		# Случайная позиция по x
		new_alien.x = float(random.randint(alien_width, self.ai_game.settings.screen_width - alien_width * 2))
		new_alien.rect.x = new_alien.x

		# Позиция по Y - чуть выше экрана, что бы он выплывал
		new_alien.rect.y = -new_alien.rect.height
		new_alien.y = float(new_alien.rect.y)

		self.ai_game.aliens.add(new_alien)

		self.ai_game.settings.aliens_left -= 1

	def spawn_alien(self):
		"""Условия спавна прищельцев"""
		current_time = pygame.time.get_ticks()
		if current_time - self.ai_game.last_alien_spawn > self.ai_game.settings.spawn_delay and self.ai_game.settings.aliens_left > 0:		
			# Уровни скорости спавна прищельцев
			if self.ai_game.settings.aliens_kill % 10 == 0:
				if not self.ai_game.boss_time:
					self.ai_game.settings.spawn_delay *= self.ai_game.settings.acceleration_waves
			self.position_alien_spawn()
			self.ai_game.last_alien_spawn = current_time

	def spawn_buff(self):
		"""Логика появления баффа 'Феликс' по таймеру во время босса"""
		current_time = pygame.time.get_ticks()
		# Проверка неуязвимости
		is_invulnerable = self.ai_game.boss_game.state in ["APPEARING", "STAND_AND_SHOOT", "SUMMON_ALIEN"]

		# Если баффов заспавнено меньше лимита и босс уязвим
		if self.ai_game.buff_spawn_count < self.ai_game.settings.max_buffs_per_game and not is_invulnerable:
			if current_time - self.ai_game.last_buff_spawn_time >= self.ai_game.settings.buff_spawn_interval:
				self.ai_game.game_sounds.play_sound("kvadrober")
				new_buff = FelixBuff(self.ai_game)
				self.ai_game.buffs.add(new_buff)

				# Обновляет счетчик и таймер
				self.ai_game.last_buff_spawn_time = current_time
				self.ai_game.buff_spawn_count += 1

	def check_collision(self):
		"""Проверка столкновении"""
		# Если прищелец ушел за экран вниз, то происходит удаление прищельца
		off_screen_aliens = [a for a in self.ai_game.aliens if a.rect.bottom >= self.ai_game.settings.screen_height]
		for alien in off_screen_aliens:
			self.ai_game.settings.aliens_kill += 1
			self.ai_game.ship.health -= self.ai_game.ship.damage
			self.ai_game.flash_alpha = 150
			explosion = Explosion(self.ai_game, alien.rect.center, size=(250, 250))
			self.ai_game.explosions.add(explosion)
			alien.kill()

		# Столкновение групп: True для пули и True для прищельца означает их удаление
		collisions_bullets_aliens = pygame.sprite.groupcollide(self.ai_game.aliens, self.ai_game.bullets, True, True)
		for alien in collisions_bullets_aliens:
			self.ai_game.game_sounds.play_sound("explosion")
			self.ai_game.settings.aliens_kill += 1
			self.ai_game.explosions.add(Explosion(self.ai_game, alien.rect.center, size=(250, 250)))
			self.ai_game.experience.add_points()

		# Проверяет, коснулся ли ship кого-то из aliens
		hits = pygame.sprite.spritecollide(self.ai_game.ship, self.ai_game.aliens, True)
		for hit in hits:
			self.ai_game.game_sounds.play_sound("explosion")
			self.ai_game.settings.aliens_kill += 1
			self.ai_game.ship.health -= self.ai_game.ship.damage
			self.ai_game.flash_alpha = 150
			self.ai_game.explosions.add(Explosion(self.ai_game, hit.rect.center, size=(250, 250)))

		# Проверяет столкновение с баффом
		buff_hits = pygame.sprite.spritecollide(self.ai_game.ship, self.ai_game.buffs, True)
		for hit in buff_hits:
			self.ai_game.game_sounds.play_sound("buff_up")
			self.ai_game.ship.health += 100
			if self.ai_game.ship.health > self.ai_game.ship.max_health:
				self.ai_game.ship.health = self.ai_game.ship.max_health
			self.ai_game.ship.buff_active = True
			self.ai_game.ship.buff_end_time = pygame.time.get_ticks() + self.ai_game.settings.buff_duration

		# Проверяет столкновения пуль с боссом
		collisions_bullets_boss = pygame.sprite.spritecollide(self.ai_game.boss_game, self.ai_game.bullets, True)
		is_vulnerable = self.ai_game.boss_game.state not in ["APPEARING", "SUMMON_ALIEN", "STAND_AND_SHOOT"]
		if is_vulnerable:
			for hit in collisions_bullets_boss:
				# Определяем, уязвим ли сейчас босс
				self.ai_game.game_sounds.play_sound("explosion")
				self.ai_game.boss_game.health -= self.ai_game.boss_game.damage
				self.ai_game.explosions.add(Explosion(self.ai_game, hit.rect.center, size=(250, 250)))
				self.ai_game.shake.start_shake(4)
				self.ai_game.boss_game.check_rage_drop()

		# Проверяет столкновения пуль босса с кораблем
		boss_hits = pygame.sprite.spritecollide(self.ai_game.ship, self.ai_game.bullets_boss, True)
		for hit in boss_hits:
			self.ai_game.ship.health -= self.ai_game.ship.damage
			self.ai_game.flash_alpha = 150
			self.ai_game.explosions.add(Explosion(self.ai_game, hit.rect.center, size=(150, 150)))
			self.ai_game.shake.start_shake(8)

		if hits or off_screen_aliens:
			self.ai_game.shake.start_shake(10)


	def difficulty_update(self):

		if self.ai_game.difficulty_game == 1:
			self.ai_game.settings.bullets_allowed = 5
			self.ai_game.settings.alien_speed_y = 1.5
			self.ai_game.settings.amplitude = 15
			self.ai_game.settings.frequency = 0.02

			# Жизни корабля
			self.ai_game.ship.max_health = 100.0
			self.ai_game.ship.health = 100.0

			self.ai_game.boss_game.max_health = 700.0
			self.ai_game.boss_game.health = 700.0
			self.ai_game.boss_game.speed = 6.0
			self.ai_game.boss_game.complexity = "Easy"


		elif self.ai_game.difficulty_game == 2:
			self.ai_game.settings.bullets_allowed = 7
			self.ai_game.settings.alien_speed_y = 2
			self.ai_game.settings.amplitude = 20
			self.ai_game.settings.frequency = 0.03

			# Жизни корабля
			self.ai_game.ship.max_health = 150.0
			self.ai_game.ship.health = 150.0

			self.ai_game.boss_game.max_health = 800.0
			self.ai_game.boss_game.health = 800.0
			self.ai_game.boss_game.speed = 10.0
			self.ai_game.boss_game.complexity = "Normal"


		elif self.ai_game.difficulty_game == 3:
			self.ai_game.settings.bullets_allowed = 10
			self.ai_game.settings.alien_speed_y = 2.5
			self.ai_game.settings.amplitude = 25
			self.ai_game.settings.frequency = 0.04
			self.ai_game.settings.acceleration_waves = 0.80

			# Жизни корабля
			self.ai_game.ship.max_health = 200.0
			self.ai_game.ship.health = 200.0

			self.ai_game.boss_game.max_health = 1000.0
			self.ai_game.boss_game.health = 1000.0
			self.ai_game.boss_game.stand_shoot_duration = 10000
			self.ai_game.boss_game.speed = 14.0
			self.ai_game.boss_game.complexity = "Hard"


		self.ai_game.settings.aliens_left = self.ai_game.settings.aliens_waves
