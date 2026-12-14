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
               "Particles": ["assets/images/cards/particles1.png", "assets/images/cards/particles2.png", "assets/images/cards/particles3.png", "assets/images/cards/particles4.png", "assets/images/cards/particles5.png", "assets/images/cards/particles6.png"],
               "Earth": "assets/images/earth.png", "Alouette1": "assets/alouette1.png"}

station_names = [
    "Singapore",
    "Ottawa, Canada",
    "Quito, Ecuador",
    "Lauder, New Zealand",
    "Darwin, Australia",
    "Woomera, Australia",
    "Thumba, India",
    "Yashima, Japan",
    "Boulder, USA",
    "Tromsø, Norway",
    "Brétigny, France",
    "Falkland Islands",
    "Kourou, French Guiana",
    "Sodankylä, Finland",
    "Ahmedabad, India",
    "Antofagasta, Chile",
    "Churchill, Canada",
    "Winkfield, UK",
    "Fort Myers, USA",
    "South Point, USA",
    "Blossom Point, USA",
    "Byrd Station, Antarctica",
    "Adélie Land, Antarctica",
    "Pretoria, South Africa",
    "Fairbanks, USA",
    "East Grand Forks, USA",
    "Resolute Bay, Canada",
    "Prince Albert, Canada",
    "St. John's, Canada",
    "Colomb-Béchar, Algeria",
    "Ouagadougou, Burkina Faso",
    "Brazzaville, Republic of the Congo",
    "Las Palmas, Spain",
    "Kerguelen Islands"
]

stars = []
for i in range(180):
    x = random.randint(0, 1000)
    y = random.randint(0, 800)
    size = random.choice([1, 1, 1, 2, 2, 3])
    brightness = random.randint(100, 255)

    colour = (brightness, brightness, random.randint(180, 255))
    stars.append((x, y, size, colour))

slot_colours = []
for i in range(7):
    brightness = random.randint(150, 175)
    slot_colours.append((brightness, brightness, random.randint(180, 255)))

# Main screen
screen = pg.display.set_mode((1000, 800))

# colours
pink_red = (255, 75, 115)
empty_colour = (65, 65, 75)


# Objects
class PowerBar:
    def __init__(self):
        self.bar_x = 650
        self.bar_y = 440
        self.bar_width = 300
        self.bar_height = 40
        self.section_width = self.bar_width // 4

    def draw(self, surface, collection_progress):
        for i in range(4):
            section_x = self.bar_x + i * self.section_width

            section_progress = max(0, min(1,
                        (collection_progress - i * 25) / 25
                    ))
            # Empty section
            pg.draw.rect(surface, empty_colour,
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
        self.popup_points = 0
        self.popup_timer = 0
        self.popup_name = ""
        self.score_multiplier = 1
        self.multiplier_timer = 0

    def update(self):
        dt = game_clock.tick(60) / 1000.0  # Delta time in seconds
        self.earth.rotate(dt)
        
        #Get Input
        pg.event.pump()  # Process event queue
        mx, my = pg.mouse.get_pos()
        L, _, _ = pg.mouse.get_pressed()
        keys = pg.key.get_pressed()

        if self.popup_timer > 0:
            self.popup_timer -= dt

        if self.multiplier_timer > 0:
            self.multiplier_timer -= dt

        if self.multiplier_timer <= 0:
            self.score_multiplier = 1

        if keys[pg.K_RETURN] and self.deck_manager.selected_cards:
            points, combo_name = self.deck_manager.check_combo()

            if points > 0:
                actual_points = int(points * self.score_multiplier)
                self.score += actual_points

                self.popup_points = actual_points
                self.popup_name = combo_name
                self.popup_timer = 1.5

                if combo_name == "FULL SWEEP":
                    self.battery.recharge((points // 200) * 10)

                elif combo_name == "SYNC IONOGRAM":
                    self.battery.recharge(15)
                    if 1.5 > self.score_multiplier:
                        self.score_multiplier = 1.5
                        self.multiplier_timer = 15

                elif combo_name == "GOLDEN IONOGRAM":
                    self.battery.recharge(30)
                    if 2 > self.score_multiplier:
                        self.score_multiplier = 2
                        self.multiplier_timer = 15

                elif combo_name == "PERFECT IONOGRAM":
                    self.battery.recharge(60)
                    if 3 > self.score_multiplier:
                        self.score_multiplier = 3
                        self.multiplier_timer = 15


        for event in pg.event.get():
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_BACKSPACE:
                    for card in self.deck_manager.selected_cards.copy():
                        self.deck_manager.remove_card(card)

                    self.deck_manager.clear_selected_cards()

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
        if self.battery.has_depleted():
            print("Battery depleted! Game over.")
            print(f"Final Score: {self.score}")
            pg.quit()
            exit()

    def draw(self, surface):
        surface.fill((0, 0, 20))  # Clear screen with black

        for x, y, size, colour in stars:
            pg.draw.rect(surface, colour, (x, y, size, size))
            
        self.deck_manager.draw_cards(surface)
        self.battery.draw(surface)
        score_font = pg.font.Font("assets/PixelifySans-VariableFont_wght.ttf", 48)
        score_text = score_font.render(f"SCORE: {self.score}", True, (255, 255, 0))
        surface.blit(score_text, score_text.get_rect(midtop=(500, 30))) 

        multiplier_font = pg.font.Font("assets/PixelifySans-VariableFont_wght.ttf", 32)
        multiplier_text = multiplier_font.render(
            f"{self.score_multiplier}x SCORE",
            True,
            (255, 110, 60)
        )
        surface.blit(multiplier_text, multiplier_text.get_rect(midtop=(500, 85)))        

        self.earth.draw(surface)

        station_font = pg.font.Font("assets/PixelifySans-VariableFont_wght.ttf", 38)
        heading_font = pg.font.Font("assets/PixelifySans-VariableFont_wght.ttf", 32)

        if self.earth.check_satellite():
            heading_text = "CURRENTLY RECEIVING"
            heading_colour = (255, 75, 75)
        else:
            heading_text = "INCOMING STATION"
            heading_colour = (150, 200, 255)

        heading = heading_font.render(heading_text, True, heading_colour)
        surface.blit(heading, (50, 320))

        if self.earth.current_station:
            station = station_font.render(self.earth.current_station, True, (255, 255, 255))
            surface.blit(station, (50, 355))

        alouette_image = pg.image.load(image_paths["Alouette1"]).convert_alpha()
        alouette_image = pg.transform.scale(alouette_image, (150, 75))        
        surface.blit(alouette_image, (735, 20))
        pg.draw.polygon(screen, (255, 255, 255), [
            (805, 95),  
            (815, 95), 
            (810, 120)   
        ])

        self.power_bar.draw(surface, self.collection_progress)
        if self.popup_timer > 0:
            points_font = pg.font.Font("assets/PixelifySans-VariableFont_wght.ttf", 54)
            popup_text = points_font.render(
                f"+{self.popup_points} {self.popup_name}!",
                True,
                (255, 255, 0)
            )
            popup_rect = popup_text.get_rect(center=(1000 // 2, 550))
            surface.blit(popup_text, popup_rect)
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
            pg.draw.rect(surface, (255, 255, 0), (x, y, card_width, card_height), 3)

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
        points = 0
        combo_name = ""

# Sync IONOGRAM Sounder + Cosmic Noise + value are same
        if len(self.selected_cards) == 2:
            types = {card.card_type for card in self.selected_cards}
            ranks = {card.rank for card in self.selected_cards}
            if "Sounder" in types and "Cosmic Noise" in types and len(ranks) == 1:
                score += 400
                for card in self.selected_cards.copy():
                    self.remove_card(card)
                self.clear_selected_cards()
                print("That's a SYNC IONOGRAM! +400 points")
                return 400, "SYNC IONOGRAM"

        # Check if selected cards are consecutive [3, 4, 5, 6 only]. If it is remove them from the deck and return True, else return False. Score goes up by 200 * card number
        if len(self.selected_cards) <= 2:
            self.clear_selected_cards()
            return 0, ""

        ranks = sorted(card.rank for card in self.selected_cards)
        if ranks == list(range(ranks[0], ranks[0] + len(ranks))):
            used = 0
            used += 200 * len(self.selected_cards)
            score += 200 * len(self.selected_cards)
            for card in self.selected_cards.copy():
                self.remove_card(card)
            self.clear_selected_cards()
            print(f"That's a CONSECUTIVE COMBO! +{used} points")
            return used, "FULL SWEEP"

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
                return 1000, "PERFECT IONOGRAM"

        # Golden IONOGRAM same value all 3 different types
        if len(self.selected_cards) == 3:
            types = {card.card_type for card in self.selected_cards}
            ranks = {card.rank for card in self.selected_cards}
            if len(types) == 3 and len(ranks) == 1:
                score += 700
                for card in self.selected_cards.copy():
                    self.remove_card(card)
                self.clear_selected_cards()
                print("That's a GOLDEN IONOGRAM! +700 points")
                return 700, "GOLDEN IONOGRAM"

        #Otherwise clear selected cards and return False
        self.clear_selected_cards()
        return 0, ""
        
    def draw_cards(self, surface):
        y_value = 625
        start_x = 50
        # Draw outlines for seven cards at the bottom of the screen and centered
        for i in range(7):
            x_value = start_x + (i * (card_width + 10))
            colour = slot_colours[i]

            pg.draw.rect(surface, colour, (x_value+1, y_value+1, card_width-2, card_height-2), 2)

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
        self.rate = 1.1
        self.decrease_rate = 0.04 * self.rate # Rate at which battery decreases

    def update(self):
        self.level -= self.decrease_rate
        if self.level < 0:
            self.level = 0

    def has_depleted(self):
        return self.level <= 0

    def recharge(self, amount):
        self.level = min(100, self.level + amount)

    def draw(self, surface):
        # Draw battery outline
        pg.draw.rect(surface, (255, 255, 255), (self.x, self.y, self.width, self.height), 2)
        # Draw battery level
        level_height = (self.level / 100) * (self.height - 4)
        pg.draw.rect(surface, (0, 255, 0), (self.x + 2, self.y + self.height - level_height - 2, self.width - 4, level_height))

        #Add battery percentage text
        font = pg.font.Font("assets/PixelifySans-VariableFont_wght.ttf", 24)
        text = font.render(f"{int(self.level)}%", True, (255, 255, 255))
        surface.blit(text, (self.x + self.width + 10, self.y + self.height / 2 - text.get_height() / 2))

class dataZone:
    def __init__(self, start_angle, width):
        self.start_angle = start_angle
        self.width = width

class Earth:
    satelliteAngle = 270
    def __init__(self):
        self.center = (800, 250)
        self.radius = 130
        self.angle = 0
        self.rotation_speed = 30
        self.current_station = random.choice(station_names)
        self.zones = [dataZone(30, 25), dataZone(130, 35), dataZone(220, 20), dataZone(300, 30)]

    def draw(self, screen):
        pg.draw.circle(screen, (30, 100, 200), self.center, self.radius-5)
        earth_image = pg.image.load(image_paths["Earth"]).convert_alpha()
        earth_image = pg.transform.scale(earth_image, (276, 276))

        # Make the image circular
        mask = pg.Surface((276, 276), pg.SRCALPHA)
        pg.draw.circle(mask, (255, 255, 255, 255), (138, 138), 138)
        earth_image.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MULT)

        # Rotate
        earth_image = pg.transform.rotate(earth_image, -self.angle)

        earth_rect = earth_image.get_rect(center=self.center)
        screen.blit(earth_image, earth_rect)
        self.draw_zones(screen)
        

    def rotate(self, dt):
            old_angle = self.angle
            was_in_zone = self.check_satellite()

            if was_in_zone:
                speed = self.rotation_speed * 0.3
            else:
                speed = self.rotation_speed * 1.11

            self.angle = (self.angle + speed * dt) % 360

            in_zone = self.check_satellite()

            if was_in_zone and not in_zone:
                self.current_station = random.choice(station_names)

            if self.angle < old_angle:
                game.battery.rate += 0.1
                game.battery.decrease_rate = 0.04 * game.battery.rate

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
