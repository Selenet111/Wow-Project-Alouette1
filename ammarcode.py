import pygame as pg
import random
import math
pg.init()
game_clock = pg.time.Clock()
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
pink_red = (235, 75, 115)
empty_color = (65, 65, 75)


# Objects
class PowerBar:
    def __init__(self):
        self.bar_x = 700
        self.bar_y = 400
        self.bar_width = 200
        self.bar_height = 20
        self.section_width = self.bar_width // 4

    def draw(self, surface, collection_progress):
        for i in range(4):
            section_x = self.bar_x + i * self.section_width

            section_progress = max(0, min(1,
                        (collection_progress - i * 25) / 25
                    ))
            # Empty section
            pg.draw.rect(surface, empty_color,
                        (section_x, self.bar_y, self.section_width - 3, self.bar_height))
            
            # Smoothly filling section
            pg.draw.rect(surface, pink_red, (section_x, self.bar_y, int((self.section_width - 3) * section_progress), self.bar_height))
    
        pg.draw.rect(surface, (220, 220, 220),
                (self.bar_x, self.bar_y, self.bar_width, self.bar_height), 2)
class GameManager:
    def __init__(self):
        self.deck_manager = DeckManager()
        self.battery = Battery(50, 50)
        self.score = 0
        self.earth = Earth()
        self.collecting = False
        self.collection_progress = 0
        self.collection_rate = 25
        self.cards_collected = 0
        self.power_bar = PowerBar()

    def update(self):
        dt = game_clock.tick(60) / 1000.0  # Delta time in seconds
        self.earth.rotate(dt)
        
        #Get Input
        pg.event.pump()  # Process event queue
        mx, my = pg.mouse.get_pos()
        L, _, _ = pg.mouse.get_pressed()
        keys = pg.key.get_pressed()

        enter_pressed = keys[pg.K_RETURN]
        if enter_pressed and self.deck_manager.selected_cards:
            if self.deck_manager.check_combo():
                print("Valid combo!")
                print(f"Score: {score}")
            else:
                print("Invalid combo!")

        #Collection
        if keys[pg.K_SPACE]:
            self.collecting = True
        else:
            self.collecting = False

        if keys[pg.K_SPACE] and self.earth.check_satellite():
            self.collection_progress = min(100, self.collection_progress + self.collection_rate * dt * 1.25)
            while self.cards_collected < 4 and self.collection_progress >= (self.cards_collected + 1) * 25 and len(self.deck_manager.cards) < 7:
                self.deck_manager.add_card()
                self.cards_collected += 1
        
        if not self.earth.check_satellite():
            self.collection_progress = 0
            self.cards_collected = 0
        
        self.deck_manager.check_card_selection((mx, my), L)

        self.battery.update()
        print(f"Battery level: {self.battery.level}%")
        if self.battery.has_depleted():
            print("Battery depleted! Game over.")
            pg.quit()
            exit()

    def draw(self, surface):
        surface.fill((0, 0, 15))  # Clear screen with black

        self.deck_manager.draw_cards(surface)
        self.battery.draw(surface)
        self.earth.draw(surface)
        
        pg.draw.polygon(screen, (255, 255, 255), [
            (805, 65),  
            (815, 65), 
            (810, 90)   
        ])
        self.power_bar.draw(surface, self.collection_progress)
        pg.display.flip()  # Update the display


class Card:
    def __init__(self, card_type, rank, display_name):
        self.card_type = card_type
        self.rank = rank
        self.display_name = display_name
        self.is_selected = False
        self.hitbox = pg.Rect(0, 0, card_width, card_height)
        self.image = pg.image.load(image_paths[card_type][rank - 1]).convert_alpha()
        self.image = pg.transform.scale(self.image, (card_width, card_height))

    def card_selected(self):
        self.is_selected = not self.is_selected

    def draw(self, surface, x, y):
        self.hitbox.topleft = (x, y)
        surface.blit(self.image, (x, y))
        if self.is_selected:
            pg.draw.rect(surface, (255, 0, 0), (x, y, card_width, card_height), 3)

class DeckManager:
    def __init__(self):
        self.cards = []
        self.selected_cards = []

    def add_card(self):
        if len(self.cards) < 7:
            card_type = random.choice(card_types)
            card_num = random.randint(1, 6)
            self.cards.append(Card(card_type, card_num, display_names[card_type][card_num - 1]))

    def add_manual_card(self, card_type, rank):
        if card_type in card_types and 1 <= rank <= 6:
            self.cards.append(Card(card_type, rank, display_names[card_type][rank - 1]))

    def remove_card(self, card):
        if card in self.cards:
            self.cards.remove(card)
            if card in self.selected_cards:
                self.selected_cards.remove(card)

    def check_card_selection(self, mouse_pos, mouse_pressed):
        for card in self.cards:
            if card.hitbox.collidepoint(mouse_pos) and mouse_pressed:
                card.card_selected()
                self.update_selected_cards(card)

    def update_selected_cards(self, card):
        if card.is_selected:
            self.selected_cards.append(card)
        else:
            self.selected_cards.remove(card)

    def clear_selected_cards(self):
        for card in self.selected_cards:
            card.is_selected = False
        self.selected_cards.clear()

    def check_combo(self):
        global score
        # Check if selected cards are consecutive [3, 4, 5, 6 only]. If it is remove them from the deck and return True, else return False. Score goes up by 200 * card number
        if len(self.selected_cards) <= 2:
            self.clear_selected_cards()
            return False

        ranks = sorted(card.rank for card in self.selected_cards)
        if ranks == list(range(ranks[0], ranks[0] + len(ranks))):
            score += 200 * sum(ranks)
            for card in self.selected_cards.copy():
                self.remove_card(card)
            self.clear_selected_cards()
            print(f"That's a CONSECUTIVE COMBO! +{200 * sum(ranks)} points")
            return True

        # Perfect IONOGRAM same value all 4 different types
        if len(self.selected_cards) == 4:
            types = {card.card_type for card in self.selected_cards}
            ranks = {card.rank for card in self.selected_cards}
            if len(types) == 4 and len(ranks) == 1:
                score += 1000
                for card in self.selected_cards.copy():
                    self.remove_card(card)
                self.clear_selected_cards()
                print("That's a PERFECT IONOGRAM! +1000 points")
                return True

        # Golden IONOGRAM same value all 3 different types
        if len(self.selected_cards) == 3:
            types = {card.card_type for card in self.selected_cards}
            ranks = {card.rank for card in self.selected_cards}
            if len(types) == 3 and len(ranks) == 1:
                score += 500
                for card in self.selected_cards.copy():
                    self.remove_card(card)
                self.clear_selected_cards()
                print("That's a GOLDEN IONOGRAM! +500 points")
                return True

        # Sync IONOGRAM Sounder + Cosmic Noise + value are same
        if len(self.selected_cards) == 2:
            types = {card.card_type for card in self.selected_cards}
            ranks = {card.rank for card in self.selected_cards}
            if "Sounder" in types and "Cosmic Noise" in types and len(ranks) == 1:
                score += 300
                for card in self.selected_cards.copy():
                    self.remove_card(card)
                self.clear_selected_cards()
                print("That's a SYNC IONOGRAM! +300 points")
                return True

        #Otherwise clear selected cards and return False
        self.clear_selected_cards()
        return False
        
    def draw_cards(self, surface):
        y_value = 625
        start_x = 50
        # Draw outlines for seven cards at the bottom of the screen and centered
        for i in range(7):
            x_value = start_x + (i * (card_width + 10))
            pg.draw.rect(surface, (255, 255, 255), (x_value, y_value, card_width, card_height), 2)

        # Draw the cards in the deck
        for i, card in enumerate(self.cards):
            if card.is_selected:
                x_value = start_x + (i * (card_width + 10))
                card.draw(surface, x_value, y_value - 100)
            else:
                x_value = start_x + (i * (card_width + 10))
                card.draw(surface, x_value, y_value)

class Battery:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 100
        self.level = 100  # Battery level from 0 to 100
        self.decrease_rate = 0.001  # Rate at which battery decreases

    def update(self):
        self.level -= self.decrease_rate
        if self.level < 0:
            self.level = 0

    def has_depleted(self):
        return self.level <= 0

    def draw(self, surface):
        # Draw battery outline
        pg.draw.rect(surface, (255, 255, 255), (self.x, self.y, self.width, self.height), 2)
        # Draw battery level
        level_height = (self.level / 100) * (self.height - 4)
        pg.draw.rect(surface, (0, 255, 0), (self.x + 2, self.y + self.height - level_height - 2, self.width - 4, level_height))

        #Add battery percentage text
        font = pg.font.Font(None, 24)
        text = font.render(f"{int(self.level)}%", True, (255, 255, 255))
        surface.blit(text, (self.x + self.width + 10, self.y + self.height / 2 - text.get_height() / 2))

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

score = 0  

game = GameManager()
while True:
    game.update()
    game.draw(screen)