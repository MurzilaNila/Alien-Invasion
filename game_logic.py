import pygame
import sys
from bullet import Bullet
from alien import Alien
import random
from graphics import Explosion


class GameLogic():

	def __init__(self, ai_game):
		self.ai_game = ai_game
		self.last_bullet_time = 0


	# def update_bullet(self):
	# 	# Удаление невидимых пуль
	# 	for bullet in self.ai_game.bullets.copy():
	# 		if bullet.rect.bottom <= 0:
	# 			self.ai_game.bullets.remove(bullet)
	def fire_bullet(self):
		"""Создание нового снаряда и включение его в группу bullets"""
		current_time = pygame.time.get_ticks()
		if current_time - self.last_bullet_time > self.ai_game.settings.bullet_delay:
			if len(self.ai_game.bullets) < self.ai_game.settings.bullets_allowed and self.ai_game.fire_bullet:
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
			if self.ai_game.settings.aliens_kill % 30 == 0:
				self.ai_game.settings.spawn_delay *= self.ai_game.settings.acceleration_waves
			self.position_alien_spawn()
			self.ai_game.last_alien_spawn = current_time

	# def check_shake(self, group1, group2):
	# 	if group1 or


	def check_collision(self):
		"""Проверка столкновении"""
		# Если прищелец ушел за экран вниз, то происходит удаление прищельца
		off_screen_aliens = [a for a in self.ai_game.aliens if a.rect.bottom >= self.ai_game.settings.screen_height]
		for alien in off_screen_aliens:
			self.ai_game.settings.aliens_kill += 1
			self.ai_game.ship.health -= self.ai_game.ship.damage
			self.ai_game.flash_alpha = 150
			explosion = Explosion(alien.rect.center, size=(250, 250))
			self.ai_game.explosions.add(explosion)
			alien.kill()

		# Столкновение групп: True для пули и True для прищельца означает их удаление
		collisions_bullets_aliens = pygame.sprite.groupcollide(self.ai_game.aliens, self.ai_game.bullets, True, True)
		for alien in collisions_bullets_aliens:
			self.ai_game.settings.aliens_kill += 1
			explosion = Explosion(alien.rect.center, size=(250, 250))
			self.ai_game.explosions.add(explosion)
			self.ai_game.experience.add_points()

		# Проверяет, коснулся ли ship кого-то из aliens
		hits = pygame.sprite.spritecollide(self.ai_game.ship, self.ai_game.aliens, True)
		for hit in hits:
			self.ai_game.settings.aliens_kill += 1
			self.ai_game.ship.health -= self.ai_game.ship.damage
			self.ai_game.flash_alpha = 150
			explosion = Explosion(hit.rect.center, size=(250, 250))
			self.ai_game.explosions.add(explosion)

		# Проверяет столкновения пуль с боссом
		if self.ai_game.boss_time and not self.ai_game.not_damage_boss:
			collisions_bullets_boss = pygame.sprite.spritecollide(self.ai_game.boss_game, self.ai_game.bullets, True)
			for hit in collisions_bullets_boss:
				# наносим урон
				self.ai_game.boss_game.health -= self.ai_game.boss_game.damage
				# Создаем взрыв
				explosion = Explosion(hit.rect.center, size=(250, 250))
				self.ai_game.explosions.add(explosion)
				# трясем экран при поподании
				self.ai_game.shake.start_shake(4)
				self.ai_game.boss_rage = True

		if hits or off_screen_aliens:
			self.ai_game.shake.start_shake(10)



	def difficulty_update(self):

		if self.ai_game.difficulty_game == 1:
			self.ai_game.settings.aliens_waves = 100
			self.ai_game.settings.bullets_allowed = 5
			self.ai_game.settings.alien_speed_y = 1.5
			self.ai_game.settings.amplitude = 15
			self.ai_game.settings.frequency = 0.02
			self.ai_game.settings.acceleration_waves = 0.85


		elif self.ai_game.difficulty_game == 2:
			self.ai_game.settings.aliens_waves = 200
			self.ai_game.settings.bullets_allowed = 7
			self.ai_game.settings.alien_speed_y = 2
			self.ai_game.settings.amplitude = 20
			self.ai_game.settings.frequency = 0.03
			self.ai_game.settings.acceleration_waves = 0.80


		elif self.ai_game.difficulty_game == 3:
			self.ai_game.settings.alien_speed_y = 2.5
			self.ai_game.settings.amplitude = 25
			self.ai_game.settings.frequency = 0.04
			self.ai_game.settings.aliens_waves = 300
			self.ai_game.settings.acceleration_waves = 0.75
			self.ai_game.settings.bullets_allowed = 10


		self.ai_game.settings.aliens_left = self.ai_game.settings.aliens_waves
		self.ai_game.settings.alien_points = 50
