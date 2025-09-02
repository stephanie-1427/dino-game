import os
import random
import math
import sys
import pygame # type: ignore

WIDTH = 623
HEIGHT = 150

pygame.init()
pygame.mixer.init() #use this line whenever sounds are included
screen = pygame.display.set_mode( (WIDTH, HEIGHT) )
pygame.display.set_caption('Dino')

class BG:

    def __init__(self, x):
        self.width = WIDTH
        self.height = HEIGHT
        self.x = x
        self.y = 0
        self.set_texture()
        self.show()

    def update(self, dx):
        self.x += dx
        #parallax infinite scrolling background
        if self.x <= -WIDTH: #is the background totally outside of the screen
            self.x = WIDTH

    def show(self):
        screen.blit(self.texture, (self.x, self.y))

    def set_texture(self):
        path = os.path.join('assets/images/bg.png')
        self.texture = pygame.image.load(path)
        self.texture = pygame.transform.scale(self.texture, (self.width, self.height))

class Dino:

    def __init__(self):
        self.width = 44
        self.height = 44
        self.x = 10
        self.y = 80
        self.texture_num = 0
        self.dy = 3 #speed of jump
        self.gravity = 1.2
        self.onground = True #tells if dino is on ground or jumping
        self.jumping = False
        self.jump_stop = 10 #where to stop the jump
        self.falling = False
        self.fall_stop = 80
        self.set_texture()
        self.set_sound()
        self.show()

    def update(self, loops): #responsible for updating the position/visual aspect of dino
        # -- jumping --
        if self.jumping:
            self.y -= self.dy
            if self.y <= self.jump_stop:
                self.fall()

        # -- falling --
        elif self.falling:
            self.y += self.gravity * self.dy
            if self.y >= self.fall_stop:
                self.stop()

        # -- walking --
        elif self.onground and loops % 4 == 0: #tells how fast/slow dino will move
            self.texture_num = (self.texture_num + 1) % 3 #loops between 0, 1, 2
            self.set_texture()


    def show(self): #responsible for showing the sprite
        screen.blit(self.texture, (self.x, self.y))

    def set_texture(self): #responsible for converting the png into game sprites
        path = os.path.join(f'assets/images/dino{self.texture_num}.png')
        self.texture = pygame.image.load(path)
        self.texture = pygame.transform.scale(self.texture, (self.width, self.height))

    def set_sound(self):
        path = os.path.join('assets/sounds/jump.wav')
        self.sound = pygame.mixer.Sound(path)

    def jump(self): #sets the booleans to value they need to be when jumping (changes the booleans)
        self.sound.play()
        self.jumping = True
        self.onground = False

    def fall(self):
        self.jumping = False
        self.falling = True

    def stop(self): #completed the jump and now on ground
        self.falling = False
        self.onground = True

class Cactus:
    
    def __init__(self, x):
        self.width = 34
        self.height = 44
        self.x = x
        self.y = 80
        self.set_texture()
        self.show()

    def update(self, dx):
        self.x += dx

    def show(self):
        screen.blit(self.texture, (self.x, self.y))

    def set_texture(self):
        path = os.path.join('assets/images/cactus.png')
        self.texture = pygame.image.load(path)
        self.texture = pygame.transform.scale(self.texture, (self.width, self.height))

class Collision:
    
    #if both objects have a distance of <35 they collide
    def between(self, obj1, obj2):
        distance = math.sqrt((obj1.x - obj2.x)**2 + (obj1.y - obj2.y)**2)
        return distance < 35 

class Score:

    def __init__(self, hs):
        self.hs = hs
        self.act = 0
        self.font = pygame.font.SysFont('monospace', 18)
        self.color = (0, 0, 0)
        self.set_sound()
        self.show()

    def update(self, loops):
        self.act = loops // 10
        self.check_hs()
        self.check_sound()

    def show(self):
        self.lbl = self.font.render(f'HI {self.hs} {self.act}', 1, self.color)
        #tells the score label to be dynamic, as score width increases then the score label adjusts position on screen
        lbl_width = self.lbl.get_rect().width 
        screen.blit(self.lbl, (WIDTH - lbl_width - 10, 10))

    def set_sound(self):
        path = os.path.join('assets/sounds/point.wav')
        self.sound = pygame.mixer.Sound(path)

    def check_hs(self):
        if self.act >= self.hs:
            self.hs = self.act

    def check_sound(self):
        if self.act % 100 == 0 and self.act != 0:
            self.sound.play()

class Game:

    def __init__(self, hs=0):
        self.bg = [BG(x=0), BG(x=WIDTH)]
        self.dino = Dino()
        self.obstacles = []
        self.collision = Collision()
        self.score = Score(hs)
        self.speed = 3
        self.playing = False #dino game doesn't start until space bar is pressed
        self.set_sound()
        self.set_labels()
        self.spawn_cactus()

    def set_labels(self):
        big_font = pygame.font.SysFont('monospace', 24, bold=True)
        small_font = pygame.font.SysFont('monospace', 18)
        self.big_lbl = big_font.render(f'G A M E  O V E R', 1, (0, 0, 0))
        self.small_lbl = small_font.render(f'press r to restart', 1, (0, 0, 0))

    def set_sound(self):
        path = os.path.join('assets/sounds/die.wav')
        self.sound = pygame.mixer.Sound(path)

    def start(self):
        self.playing = True

    def over(self):
        self.sound.play()
        screen.blit(self.big_lbl, (WIDTH // 2 - self.big_lbl.get_width() // 2, HEIGHT // 4)) #centers the label
        screen.blit(self.small_lbl, (WIDTH // 2 - self.small_lbl.get_width() // 2, HEIGHT // 2))
        self.playing = False

    def tospawn(self, loops):
        return loops % 100 == 0

    def spawn_cactus(self): #spawns new cactus in obstacles list
        # list with cactus
        if len(self.obstacles) > 0:
            #recall the previous cactus position
            prev_cactus = self.obstacles[-1]
            x = random.randint(prev_cactus.x + self.dino.width + 84, WIDTH + prev_cactus.x + self.dino.width + 84) #1st param = return a cactus between x + width of dino + more space

        # empty list
        else:
            x = random.randint(WIDTH + 100, 1000)

        #create new cactus
        cactus = Cactus(x)
        self.obstacles.append(cactus)

    def restart(self):
        self.__init__(hs=self.score.hs)

def main():

    #objects
    game = Game()
    dino = game.dino

    #variables
    clock = pygame.time.Clock()
    loops = 0
    over = False

    # main loop
    while True:

        if game.playing:
            loops += 1

            # --- BG ---
            for bg in game.bg:
                bg.update(-game.speed)
                bg.show()

            # --- dino ---
            dino.update(loops)
            dino.show()

            # --- obstacles ---
            if game.tospawn(loops):
                game.spawn_cactus()

            for cactus in game.obstacles:
                cactus.update(-game.speed)
                cactus.show()

                #collision
                if game.collision.between(dino, cactus):
                    over = True

            if over:
                game.over()

            # --- score ---
            game.score.update(loops)
            game.score.show()

        # events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not over:
                        if dino.onground:
                            dino.jump()

                        if not game.playing:
                            game.start()

                if event.key == pygame.K_r:
                    game.restart()
                    dino = game.dino #when restarting the game a NEW dino is needed
                    loops = 0
                    over = False
        
        clock.tick(80)
        pygame.display.update()

main()