import pygame as pg
import random
import math
pg.init()

card_width = 120
card_height = 135


#Constants
card_types = ["Sounder", "VLF Wave", "Cosmic Noise", "Particles"]
display_names = {"Sounder": ["1.0 MHz", "2.5 MHz", "4.5 MHz", "6.5 MHz", "9.0 MHz", "11.5 MHz"],
                 "VLF Wave": ["0.4 kHz", "1.5 kHz", "3.0 kHz", "5.0 kHz", "7.5 kHz", "10 kHz"],
                 "Cosmic Noise": ["1.0 MHz", "2.5 MHz", "4.5 MHz", "6.5 MHz", "9.0 MHz", "11.5 MHz"],
                 "Particles": ["0.04 MeV", "0.5 MeV", "3.9 MeV", "5 MeV", "700 MeV", "2,800 MeV"]}

image_paths = {"Sounder": ["assets/images/cards/sounder1.png", "assets/images/cards/sounder2.png", "assets/images/cards/sounder3.png", "assets/images/cards/sounder4.png", "assets/images/cards/sounder5.png", "assets/images/cards/sounder6.png"],
               "VLF Wave": ["assets/images/cards/vlf1.png", "assets/images/cards/vlf2.png", "assets/images/cards/vlf3.png", "assets/images/cards/vlf4.png", "assets/images/cards/vlf5.png", "assets/images/cards/vlf6.png"],
               "Cosmic Noise": ["assets/images/cards/cosmic1.png", "assets/images/cards/cosmic2.png", "assets/images/cards/cosmic3.png", "assets/images/cards/cosmic4.png", "assets/images/cards/cosmic5.png", "assets/images/cards/cosmic6.png"],
               "Particles": ["assets/images/cards/particles1.png", "assets/images/cards/particles2.png", "assets/images/cards/particles3.png", "assets/images/cards/particles4.png", "assets/images/cards/particles5.png", "assets/images/cards/particles6.png"]}
# Main screen
screen = pg.display.set_mode((1000, 800))

# Colors

# Objects
class Card:
    def __init__(self, card_type, rank, display_name):
        self.card_type = card_type
        self.rank = rank
        self.display_name = display_name
        self.is_selected = False
        self.image = pg.image.load(image_paths[card_type][rank - 1]).convert_alpha()
        self.image = pg.transform.scale(self.image, (card_width, card_height))

    def card_selected(self):
        self.is_selected = not self.is_selected

    def draw(self, surface, x, y):
        surface.blit(self.image, (x, y))
        if self.is_selected:
            pg.draw.rect(surface, (255, 0, 0), (x, y, card_width, card_height), 3)

class DeckManager:
    def __init__(self):
        self.cards = []


    def add_card(self):
        card_type = random.choice(card_types)
        card_num = random.randint(1, 6)
        self.cards.append(Card(card_type, card_num, display_names[card_type][card_num - 1]))

    def draw_cards(self, surface):
        y_value = 625
        start_x = 50
        # Draw outlines for seven cards at the bottom of the screen and centered
        for i in range(7):
            x_value = start_x + (i * (card_width + 10))
            pg.draw.rect(surface, (255, 255, 255), (x_value, y_value, card_width, card_height), 2)

        # Draw the cards in the deck
        for i, card in enumerate(self.cards):
            x_value = start_x + (i * (card_width + 10))
            card.draw(surface, x_value, y_value)

class dataZone:
    def __init__(self, start_angle, width):
        self.start_angle = start_angle
        self.width = width

class Earth:
    satelliteAngle = 270
    def __init__(self):
        self.center = (800, 220)
        self.radius = 130
        self.angle = 0
        self.rotation_speed = 30
        self.zones = [dataZone(30, 25), dataZone(130, 35), dataZone(220, 20), dataZone(300, 30)]

    def draw(self, screen):
        pg.draw.circle(screen, (30, 100, 200), self.center, self.radius)
        self.draw_zones(screen)

    def rotate(self, dt):
         if self.check_satellite():
            speed = self.rotation_speed * 0.3
         else:
            speed = self.rotation_speed * 1.11
         self.angle = (self.angle + speed * dt) % 360

    def get_zone_angle(self, zone):
        return (zone.start_angle + self.angle) % 360

    def draw_zones(self, screen):
        for zone in self.zones:
            start = self.get_zone_angle(zone)
            end = start + zone.width

            points = []

            for angle in range(int(start), int(end) + 1):
                rad = math.radians(angle)

                x = self.center[0] + self.radius * math.cos(rad)
                y = self.center[1] + self.radius * math.sin(rad)

                points.append((int(x), int(y)))

            if len(points) >= 2:
                pg.draw.lines(screen, (255, 0, 0), False, points, 8)
    def check_satellite(self):
        for zone in self.zones:
            start = self.get_zone_angle(zone)
            end = start + zone.width

            if start <= self.satelliteAngle <= end:
                return True

        return False


    
#progress bar
bar_x = 700
bar_y = 400
bar_width = 200
bar_height = 20
section_width = bar_width // 4
pink_red = (235, 75, 115)
empty_color = (65, 65, 75)


clock = pg.time.Clock()
myEarth = Earth()
myDeck = DeckManager()
myDeck.add_card()
myDeck.add_card()
collecting = False
collection_progress = 0
collection_rate = 25
cards_collected = 0

while True:
    dt = clock.tick(60) / 1000
    screen.fill((0, 0, 15))
    keys = pg.key.get_pressed()

    myEarth.rotate(dt)
    myEarth.draw(screen)


    for event in pg.event.get():
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_SPACE:
                collecting = True
        if event.type == pg.KEYUP:
            if event.key == pg.K_SPACE:
                collecting = False

    if keys[pg.K_SPACE] and myEarth.check_satellite():
        collection_progress = min(100, collection_progress + collection_rate * dt * 1.25)

        while cards_collected < 4 and collection_progress >= (cards_collected + 1) * 25 and len(myDeck.cards) < 7:
            myDeck.add_card()
            cards_collected += 1

    if not myEarth.check_satellite():
        collection_progress = 0
        cards_collected = 0

    

    for i in range(4):
        section_x = bar_x + i * section_width

        # How much of this section is filled (0.0 to 1.0)
        section_progress = max(0, min(1,
            (collection_progress - i * 25) / 25
        ))

        # Empty section
        pg.draw.rect(screen, empty_color,
                    (section_x, bar_y, section_width - 3, bar_height))

        # Smoothly filling section
        pg.draw.rect(screen, pink_red,
                    (section_x, bar_y,
                    int((section_width - 3) * section_progress), bar_height))
    pg.draw.rect(screen, (220, 220, 220),
        (bar_x, bar_y, bar_width, bar_height), 2)



    
    pg.draw.polygon(screen, (255, 255, 255), [
    (805, 65),  
    (815, 65), 
    (810, 90)   
])
    myDeck.draw_cards(screen)
    pg.display.flip()  # Update the display