import pygame as pg
import random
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
        # Check if selected cards are consecutive and of the same type [3, 4, 5, 6 only]. If it is remove them from the deck and return True, else return False. Score goes up by 200 * card number
        if len(self.selected_cards) <= 2:
            self.clear_selected_cards()
            return False
        if all(card.card_type == self.selected_cards[0].card_type for card in self.selected_cards):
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



score = 0  

myDeck = DeckManager()
myDeck.add_card()
myDeck.add_card()
myDeck.add_card()
# Test 1 Consecutive cards of the same type
myDeck.add_manual_card("Sounder", 1)
myDeck.add_manual_card("Sounder", 2)
myDeck.add_manual_card("Sounder", 3)
myDeck.add_manual_card("Sounder", 4)

# Test 2 Perfect IONOGRAM
# myDeck.add_manual_card("Sounder", 5)
# myDeck.add_manual_card("VLF Wave", 5)
# myDeck.add_manual_card("Cosmic Noise", 5)
# myDeck.add_manual_card("Particles", 5)

# Test 3 Golden IONOGRAM
# myDeck.add_manual_card("Sounder", 6)
# myDeck.add_manual_card("VLF Wave", 6)
# myDeck.add_manual_card("Cosmic Noise", 6)

# # Test 4 Sync IONOGRAM
# myDeck.add_manual_card("Sounder", 4)
# myDeck.add_manual_card("Cosmic Noise", 4)


while True:
    #Mouse
    mx, my = pg.mouse.get_pos()
    L, _, _ = pg.mouse.get_pressed()
    keys = pg.key.get_pressed()

    enter_pressed = keys[pg.K_RETURN]
    if enter_pressed and myDeck.selected_cards:
        if myDeck.check_combo():
            print("Valid combo!")
            print(f"Score: {score}")
        else:
            print("Invalid combo!")
    
    pg.event.pump()  # Process event queue
    myDeck.check_card_selection((mx, my), L)





    screen.fill((0, 128, 0))  # Fill the screen with a green background
    myDeck.draw_cards(screen)
    pg.display.flip()  # Update the display