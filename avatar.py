import pygame

is_talking = False


def set_talking(state):
	global is_talking
	is_talking = state


def run_avatar():

	pygame.init()

	width, height = 800, 600
	screen = pygame.display.set_mode((width, height))
	pygame.display.set_caption("Michael")

	clock = pygame.time.Clock()

	img1 = pygame.image.load("image1.png").convert_alpha()
	img2 = pygame.image.load("image2.png").convert_alpha()

	img1 = pygame.transform.scale(img1, (width, height))
	img2 = pygame.transform.scale(img2, (width, height))

	running = True

	while running:

		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False

		screen.fill((0, 0, 0))

		if is_talking:
			screen.blit(img2, (0, 0))
		else:
			screen.blit(img1, (0, 0))

		pygame.display.flip()
		clock.tick(60)

	pygame.quit()