import pygame as pg
import random
pg.init()

#Constants
card_types = ["Sounder", "VLF Wave", "Cosmic Noise", "Particles"]
display_names = {"Sounder": ["1.0 MHz", "2.5 MHz", "4.5 MHz", "6.5 MHz", "9.0 MHz", "11.5 MHz"],
                 "VLF Wave": ["0.4 kHz", "1.5 kHz", "3.0 kHz", "5.0 kHz", "7.5 kHz", "10 kHz"],
                 "Cosmic Noise": ["1.0 MHz", "2.5 MHz", "4.5 MHz", "6.5 MHz", "9.0 MHz", "11.5 MHz"],
                 "Particles": ["0.04 MeV", "0.5 MeV", "3.9 MeV", "5 MeV", "700 MeV", "2,800 MeV"]}

# Main screen
screen = pg.display.set_mode((1000, 800))

# Colors

# Objects
class Card:
    def __init__(self, card_type, rank, display_name):
        self.hitbox = pg.Rect(0, 0, 100, 150)
        self.card_type = card_type
        self.rank = rank
        self.display_name = display_name
        self.is_selected = False

    def move_card(self, x, y):
        self.hitbox.topleft = (x, y)

    def card_selected(self):
        self.is_selected = not self.is_selected

    def draw(self, surface, x, y):
        # Draw the card background
        pg.draw.rect(surface, (255, 255, 255), (x, y, 100, 150))
        pg.draw.rect(surface, (0, 0, 0), (x, y, 100, 150), 2)

        # Draw the card rank and type
        font = pg.font.Font(None, 36)
        text = font.render(f"{self.rank} of {self.card_type}", True, (0, 0, 0))
        surface.blit(text, (x + 10, y + 10))

        # Draw selection indicator
        if self.is_selected:
            pg.draw.rect(surface, (255, 0, 0), (x - 5, y - 5, 110, 160), 3)

class DeckManager:
    def __init__(self):
        self.cards = []


    def add_card(self):
        card_type = random.choice(card_types)
        card_num = random.randint(1, 6)
        self.cards.append(Card(card_type, card_num, display_names[card_type][card_num - 1]))

    def draw_cards(self, surface):
        y_value = 625
        # Draw outlines for seven cards at the bottom of the screen and centered
        offset_x = (surface.get_width() - (7 * 100 + 6 * 10)) // 2
        for i in range(7):
            pg.draw.rect(surface, (255, 255, 255), (50 + i * 110, y_value, 100, 150))
            pg.draw.rect(surface, (0, 0, 0), (50 + i * 110, y_value, 100, 150), 2)
        # Draw the cards in the deck
        for i, card in enumerate(self.cards):
            card.draw(surface, 50 + i * 110, y_value)
            
myDeck = DeckManager()
myDeck.add_card()
myDeck.add_card()

while True:
    screen.fill((0, 128, 0))  # Fill the screen with a green background
    myDeck.draw_cards(screen)
    pg.display.flip()  # Update the display