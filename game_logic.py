import pygame
import sys
from bullet import Bullet
from alien import Alien
import random


class GameLogic():

	def __init__(self, ai_game):
		self.ai_game = ai_game


	def update_bullet(self):
		# Удаление невидимых пуль
		for bullet in self.ai_game.bullets.copy():
			if bullet.rect.bottom <= 0:
				self.ai_game.bullets.remove(bullet)
	def fire_bullet(self):
		"""Создание нового снаряда и включение его в группу bullets"""
		if len(self.ai_game.bullets) < self.ai_game.setting.bullets_allowed:
			new_bullet = Bullet(self.ai_game)
			self.ai_game.bullets.add(new_bullet)



	def spawn_alien(self):
		"""Создает прищельца в случайной позиции над аерхней границей экрана"""
		new_alien = Alien(self.ai_game)
		alien_width = new_alien.rect.width

		# Случайная позиция по x
		new_alien.x = random.randint(0, self.ai_game.setting.screen_width - alien_width * 2)
		new_alien.rect.x = new_alien.x

		# Позиция по Y - чуть выше экрана, что бы он выплывал
		new_alien.rect.y = -new_alien.rect.height
		new_alien.y = float(new_alien.rect.y)

		self.ai_game.aliens.add(new_alien)
	def current_time(self):
		current_time = pygame.time.get_ticks()
		if current_time - self.ai_game.last_alien_spawn > self.ai_game.setting.spawn_delay and current_time < self.ai_game.setting.end_delay:
			self.spawn_alien()
			self.ai_game.last_alien_spawn = current_time
			# Уровни скорости спавна прищельцев
			if self.ai_game.last_alien_spawn > 30000:
				self.ai_game.setting.spawn_delay = 1500
			if self.ai_game.last_alien_spawn > 60000:
				self.ai_game.setting.spawn_delay = 500
			if self.ai_game.last_alien_spawn > 90000:
				self.ai_game.setting.spawn_delay = 250



	def check_collision(self):
		off_screen_aliens = [a for a in self.ai_game.aliens if a.rect.top >= self.ai_game.setting.screen_height]

		for alien in off_screen_aliens:
			self.ai_game.ship.health -= self.ai_game.ship.damage
			self.ai_game.flash_alpha = 150
			alien.kill()

		# Столкновение групп: True для пули и True для прищельца означает их удаление
		collisions_bullets_aliens = pygame.sprite.groupcollide(self.ai_game.bullets, self.ai_game.aliens, True, True)
		if collisions_bullets_aliens:
			for aliens in collisions_bullets_aliens.values():
				for _ in aliens:
					self.ai_game.exp.add_points()

		# Проверяет, коснулся ли ship кого-то из aliens
		hits = pygame.sprite.spritecollide(self.ai_game.ship, self.ai_game.aliens, True)
		for hit in hits:
			self.ai_game.ship.health -= self.ai_game.ship.damage
			self.ai_game.flash_alpha = 150