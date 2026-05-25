import pygame
from pygame.sprite import Sprite
import math
import random


class BossTargetedBullet(Sprite):
	"Прицельный снаряд"
	def __init__(self, ai_game, boss):
		super().__init__()
		self.ai_game = ai_game

		# Загружаем изображение
		self.original_image = pygame.image.load(self.ai_game.game_logic.resource_path("images/bullet_boss.png")).convert_alpha()

		# Позиционируем пулю по центру босса
		self.rect = self.original_image.get_rect()
		self.rect.center = boss.rect.center

		self.x = float(self.rect.x)
		self.y = float(self.rect.y)

		# --- Расчет направления на игрока ---
		dx = ai_game.settings.screen_width / 2
		dy = ai_game.settings.screen_height

		if hasattr(ai_game, 'ship'):
			dx = ai_game.ship.rect.centerx - self.rect.centerx
			dy = ai_game.ship.rect.centery - self.rect.centery

		# Вычисляем угол в радианах между боссом и игроком
		angle_rad = math.atan2(dy, dx)

		# Раскладываем скорость на состовляющие X и Y с помощью синуса и косинуса
		self.velocity_x = boss.speed_targeted * math.cos(angle_rad)
		self.velocity_y = boss.speed_targeted * math.sin(angle_rad)

		# --- Поворот спрайта ---
		angle_deg = -math.degrees(angle_rad) + 90

		self.image = pygame.transform.rotate(self.original_image, angle_deg)
		self.rect = self.image.get_rect(center=self.rect.center)

	def update(self):
		"""Движение пули по заданной траектории"""
		self.x += self.velocity_x
		self.y += self.velocity_y

		self.rect.x = self.x
		self.rect.y = self.y

		# Удаляем пулю если она вылетела за любые границы экрана
		if (self.rect.bottom < 0 or
				self.rect.top > self.ai_game.settings.screen_height or
				self.rect.right < 0 or
				self.rect.left > self.ai_game.settings.screen_width):
				self.kill()


class BossBullet(Sprite):
	"""Класс для управления отдельными снарядом босса"""
	def __init__(self, ai_game, boss):
		super().__init__()
		self.ai_game = ai_game
		# Настройка пуль босса
		self.image = pygame.image.load(self.ai_game.game_logic.resource_path("images/bullet_boss.png")).convert_alpha()
		self.rect = self.image.get_rect()

		# Позиционируем пулю в руке босса при создании
		bullet_offset_x = 80
		bullet_offset_y = boss.rect.height // 4.5
		self.rect.centerx = boss.rect.centerx + bullet_offset_x
		self.rect.centery = boss.rect.centery + bullet_offset_y

		self.y = float(self.rect.y)
		self.speed = 5.0 # Скорость полета пули


	def update(self):
		"""Перемещение пули вниз"""
		self.y += self.speed
		self.rect.y = self.y
		# Если пуля вышла за границы
		if self.rect.top > self.ai_game.settings.screen_height:
			self.kill()


class FelixBuff(Sprite):
	"""Баф Феликс"""
	def __init__(self, ai_game):
		super().__init__()
		self.ai_game = ai_game

		# Загружаем изображение
		self.image = pygame.image.load(self.ai_game.game_logic.resource_path("images/felix.png")).convert_alpha()
		self.rect = self.image.get_rect()

		# Появляется сверху в случайном месте (по оси x)
		self.rect.x = random.randint(0, self.ai_game.settings.screen_width - self.rect.width)
		self.rect.y = -self.rect.height

		self.y = float(self.rect.y)

	def update(self):
		"""Падение баффа вниз"""
		self.y += self.ai_game.settings.buff_speed
		self.rect.y = self.y

		# Удаляем если вылетел за пределы экрана
		if self.rect.top > self.ai_game.settings.screen_height:
			self.ai_game.game_sounds.stop_sound("kvadrober")
			self.kill()


class Boss(Sprite):

	def __init__(self, ai_game):
		super().__init__()
		self.ai_game = ai_game

		self.screen = self.ai_game.screen
		self.screen_rect = self.ai_game.screen.get_rect()

		# Згрузка босса
		self.image = pygame.image.load(self.ai_game.game_logic.resource_path("images/boss.png")).convert_alpha()
		self.rect = self.image.get_rect()

		# Загрузка Щита
		self.shield_image = pygame.image.load(self.ai_game.game_logic.resource_path("images/shield.png")).convert_alpha()
		self.shield_image = pygame.transform.scale(self.shield_image, (self.rect.width + 70, self.rect.height + 40))
		self.shield_end_time = 0

		# Начальная позиция
		self.rect.centerx = self.screen_rect.centerx
		self.rect.bottom = 0
		self.y = float(self.rect.y)
		self.x = float(self.rect.x)

		self.current_amplitude_x = 0.0

		# Жизни
		self.max_health = 700.0
		self.health = 700.0
		self.damage = 5
		self.rage_damage_limit = 100

		# состояние боссв "APPEARING", "RAGE", "STAND_AND_SHOOT", "SUMMON_ALIEN", "REST"
		self.state = "APPEARING"
		# Сложность "Easy", "Normal", "Hard"
		self.complexity = "Easy"

		# Настроики фазы отдыха (REST)
		self.rest_start_time = 0 # Таймер начала отдыха
		self.rest_duration = 5000 # Время отдыха в миллисекундах (5 секунд)
		self.health_at_rest_start = 0 # HP в момент начала отдыха
		self.rest_damage_limit = 100 # Сколько урона игрок может нанести за отдых максимум

		# настройка фазы STAND_AND_SHOOT
		self.stand_shoot_start_time = 0
		self.stand_shoot_duration = 6000

		# Настроика фазы SUMMON_ALIEN
		self.summon_start_time = 0
		self.summon_duration = 10000

		# Настроика таймера стрельбы
		self.delay_bullet = 1000
		self.bullet_acceleration = 0.85
		self.last_bullet_time = pygame.time.get_ticks()
		self.shot_count = 0
		# Скорость пули с авто навидением
		self.speed_targeted = 12


	def health_boss_bar_on_surface(self, surface):
		bar_health_width = 15
		bar_health_height = 700

		bar_x = 30
		bar_y = 50

		health_ratio = max(0, min(self.health / self.max_health, 1))
		fill_height = health_ratio * bar_health_height

		if self.state == "REST":
			color_health = (0, 191, 255) # Голубой во время отдыха
		elif self.state == "SUMMON_ALIEN":
			color_health = (138, 43, 226) # Фиолетовый
		elif self.state == "STAND_AND_SHOOT":
			color_health = (255, 105, 180) # Розовый/Пурпурный
		elif (self.health / self.max_health) <= 0.3:
			color_health = (255, 0, 0)
		elif (self.health / self.max_health) <= 0.5:
			color_health = (255, 255, 0)
		else:
			color_health = (0, 255, 0)

		full_rect = pygame.Rect(bar_x, bar_y, bar_health_width, bar_health_height)
		fill_rect = pygame.Rect(bar_x, bar_y + (bar_health_height - fill_height), bar_health_width, fill_height)

		pygame.draw.rect(surface, (40, 40, 40), full_rect)
		pygame.draw.rect(surface, color_health, fill_rect)
		pygame.draw.rect(surface, (255, 255, 255), full_rect, width=2)


	def update_position_boss(self):
		current_time = pygame.time.get_ticks()
		# --- Состояние 1: Появление ---
		if self.state == "APPEARING":
			self.ai_game.last_buff_spawn_time = pygame.time.get_ticks()
			# Медленно выплываем сверху
			self.y += 0.7 # Скорость появления
			self.rect.y = self.y
			self.ai_game.shake.start_shake(40)
			self.ai_game.flash_alpha = 150
			# Если дошли до нужной точки
			if self.rect.y >= self.ai_game.settings.boss_final_y:
				self.ai_game.game_sounds.play_background_music("boss_fight_music", -1)
				self.enter_rage_phase()

		# --- Состояние 2: Рейдж (Атака)
		elif self.state == "RAGE":
			# Постепенно увеличиваем амплитуду до той, что в настроиках
			if self.current_amplitude_x < self.ai_game.settings.amplitude_boss_x:
				self.current_amplitude_x += 10.0 # скорость нарастания рывков
				self.ai_game.shake.start_shake(20)
				self.ai_game.flash_alpha = 150

			self.ai_game.game_logic.spawn_alien()

			# Движение по X и Y
			time_factor = pygame.time.get_ticks() * 0.001
			offset_x = self.current_amplitude_x * math.sin(time_factor * self.ai_game.settings.frequency_boss_x)
			self.rect.centerx = self.screen_rect.centerx + offset_x

			offset_y = self.ai_game.settings.amplitude_boss_y * math.cos(time_factor * self.ai_game.settings.frequency_boss_y)
			self.rect.centery = self.ai_game.settings.start_y + offset_y

			# Автоматическая стрельба в рейдж моде
			self.fire_bullet_logic()

		# --- Состояние 3: Стоит и стреляет наводящими
		elif self.state == "STAND_AND_SHOOT":
			# Зависает по центру, как при отдыхе
			time_factor = pygame.time.get_ticks() * 0.001
			offset_y = self.ai_game.settings.amplitude_boss_y * math.cos(time_factor * self.ai_game.settings.frequency_boss_y)
			self.rect.centery = self.ai_game.settings.start_y + offset_y
			self.rect.centerx = self.screen_rect.centerx

			# В этой фазе он стреляет ТОЛЬКО прицельными пулями
			self.fire_only_targeted_bullets()
			# Проверяем , вышло ли время стрельбы
			if current_time - self.stand_shoot_start_time >= self.stand_shoot_duration:
				self.enter_rest_phase()

		# --- Состояние 4: Призыв прищельцев
		elif self.state == "SUMMON_ALIEN":
			time_factor = pygame.time.get_ticks() * 0.001
			offset_y = self.ai_game.settings.amplitude_boss_y * math.cos(time_factor * self.ai_game.settings.frequency_boss_y)
			self.rect.centery = self.ai_game.settings.start_y + offset_y
			self.rect.centerx = self.screen_rect.centerx

			self.ai_game.game_logic.spawn_alien()

			self.fire_only_targeted_bullets()

			if random.random() < 0.15:
				self.ai_game.shake.start_shake(10)

			time_passed = current_time - self.summon_start_time >= self.summon_duration
			all_aliens_dead = len(self.ai_game.aliens) == 0 and self.ai_game.settings.aliens_left == 0

			if current_time - self.summon_start_time >= self.summon_duration and self.complexity == "Hard":
				self.shield_end_time = pygame.time.get_ticks() + self.stand_shoot_duration
				self.enter_stand_and_shoot_phase()
			elif current_time - self.summon_start_time >= self.summon_duration:
				self.shield_end_time = pygame.time.get_ticks() + self.stand_shoot_duration
				self.enter_rest_phase()

		#  --- Состояние 5: Отдых ---
		elif self.state == "REST":
			# Босс зависает по центру, немного покачиваясь
			time_factor = pygame.time.get_ticks() * 0.001
			offset_y = self.ai_game.settings.amplitude_boss_y * math.cos(time_factor * self.ai_game.settings.frequency_boss_y)
			self.rect.centery = self.ai_game.settings.start_y + offset_y
			self.rect.centerx = self.screen_rect.centerx
			# Урон нанесенный во время отдыха
			damage_taken = self.health_at_rest_start - self.health
			# Условия вызода из отдыха: прошло время ИЛИ нанесли слишком много урона
			time_passed = current_time - self.rest_start_time >= self.rest_duration
			damage_exceeded = damage_taken >= self.rest_damage_limit

			if time_passed or damage_exceeded:
				self.enter_rage_phase()


	def enter_rage_phase(self):
		"""Переход в фазу ярости"""
		self.state = "RAGE"
		# self.ai_game.boss_rage = True
		self.current_amplitude_x = 0.0

		self.ai_game.settings.aliens_left += 999
		if self.complexity == "Easy":
			self.bullet_acceleration = 0.75
			self.ai_game.settings.spawn_delay = 5000
		elif self.complexity == "Normal":
			self.bullet_acceleration = 0.75
			self.ai_game.settings.spawn_delay = 4000
		elif self.complexity == "Hard":
			self.ai_game.settings.spawn_delay = 3000
			self.bullet_acceleration = 0.70
			if self.delay_bullet < 250:
				self.delay_bullet = 250

		self.delay_bullet = int(self.delay_bullet * self.bullet_acceleration)

		# Запоминаем точку hp когда снимем rage_damage_limit он снова устанет
		self.rage_gate_health = self.health - self.rage_damage_limit

	def enter_stand_and_shoot_phase(self):
		"""Переход в режим стационарного обстрела"""
		self.state = "STAND_AND_SHOOT"
		self.stand_shoot_start_time = pygame.time.get_ticks()

	def enter_rest_phase(self):
		"""Переход в фазу отдыха"""
		self.state = "REST"
		self.rest_start_time = pygame.time.get_ticks()
		self.health_at_rest_start = self.health

	def enter_summon_alien(self):
		"""Переход в фазу призыва"""
		self.state = "SUMMON_ALIEN"
		self.summon_start_time = pygame.time.get_ticks()

		self.ai_game.settings.aliens_left += 20
		self.ai_game.settings.spawn_delay = 250

		self.ai_game.last_alien_spawn = pygame.time.get_ticks()

	def check_rage_drop(self):
		"""Вызывается из game_logic при поподании пули, чтобы проверить не пора ли боссу отдохнуть"""
		if self.state == "RAGE" and self.health <= self.rage_gate_health:
			self.ai_game.settings.aliens_left = 0
			if self.complexity == "Normal" or self.complexity == "Hard":
				self.enter_summon_alien()
				self.shield_end_time = pygame.time.get_ticks() + self.summon_duration
			else:
				# Если жизни больше половины, сразу идет отдыхать
				self.enter_rest_phase()

	def fire_bullet_logic(self):
		"""Логика создания новой пули по таймеру"""
		current_time = pygame.time.get_ticks()
		if current_time - self.last_bullet_time > self.delay_bullet:
			self.shot_count += 1
			if self.shot_count % 10 == 0:
				new_bullet = BossTargetedBullet(self.ai_game, self)
			else:
				new_bullet = BossBullet(self.ai_game, self)

			self.ai_game.bullets_boss.add(new_bullet)
			self.last_bullet_time = current_time

	def fire_only_targeted_bullets(self):
		"""Логика стрельбы исключительно прицельными пулями во время STAND_AND_SHOOT"""
		current_time = pygame.time.get_ticks()
		if current_time - self.last_bullet_time > self.delay_bullet:
			new_bullet = BossTargetedBullet(self.ai_game, self)
			self.ai_game.bullets_boss.add(new_bullet)
			self.last_bullet_time = current_time

	def draw_shield(self, surface):
		if self.state in ["APPEARING", "SUMMON_ALIEN", "STAND_AND_SHOOT"]:
			current_time = pygame.time.get_ticks()

			if hasattr(self, 'shield_end_time'):
				time_left = self.shield_end_time - current_time

				if 0 < time_left < 3000:
					if (current_time // 200) % 2 == 0:
						return
				if time_left <= 0:
					return

			shield_rect = self.shield_image.get_rect(center=self.rect.center)
			surface.blit(self.shield_image, shield_rect)

	def blitme_boss_on_surface(self, surface):
		surface.blit(self.image, self.rect)

	def reset_boss(self):
		"""Возвращает босса в начальное состояние"""
		self.rect.centerx = self.screen_rect.centerx
		self.rect.bottom = 0
		self.current_amplitude_x = 0.0
		self.shot_count = 0
		# self.current_amplitude_y = 0.0
		self.y = float(self.rect.y)
		self.health = self.max_health
		self.state = "APPEARING"
		self.delay_bullet = 1000
		self.rest_start_time = 0