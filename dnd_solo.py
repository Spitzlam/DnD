import random
import time
import sys
import json
import os

# --- GAME CONSTANTS ---
SAVE_FILE = 'savegame.json'

# --- GAME ENGINE & UTILITIES ---

def type_text(text, delay=0.03):
    """Effect to type text out like an RPG."""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def roll_die(sides):
    return random.randint(1, sides)

def get_modifier(score):
    """Standard D&D modifier calculation: (Score - 10) / 2."""
    return (score - 10) // 2

def print_separator():
    print("-" * 60)

# --- CHARACTER CLASS (Display Fix Applied Here) ---

class Character:
    def __init__(self, name, description, hp_formula, stats, speed, special, current_hp=None):
        self.name = name
        self.description = description
        self.hp_formula = hp_formula
        self.stats = stats 
        self.speed = speed
        self.special = special
        self.max_hp = self.calculate_initial_hp()
        self.current_hp = current_hp if current_hp is not None else self.max_hp

    def calculate_initial_hp(self):
        parts = self.hp_formula.split('+')
        die_part = parts[0].strip().upper() 
        bonus = int(parts[1].strip()) if len(parts) > 1 else 0
        sides = int(die_part.replace('D', ''))
        return sides + bonus

    def roll_check(self, stat_name, dc=12):
        """Rolls a D20 + Modifier against a default DC of 12."""
        score = self.stats.get(stat_name, 10)
        mod = get_modifier(score)
        roll = roll_die(20)
        total = roll + mod
        
        print(f"\n[🎲] **{self.name}** attempts a **{stat_name}** check (DC {dc})...")
        time.sleep(0.5)
        print(f"      Roll: {roll} | Modifier: {mod:+} | **TOTAL: {total}**")
        return total, total >= dc

    def display_sheet(self):
        # FIX: Removed the extra "THE HERO" title from the sheet display
        print_separator()
        print(f"NAME: {self.name}") 
        print(f"DESC: {self.description}")
        print(f"HP:   {self.current_hp}/{self.max_hp}")
        print(f"SPD:  {self.speed}")
        print("STATS:")
        for stat, score in self.stats.items():
            mod = get_modifier(score)
            print(f"  {stat}: {score} ({mod:+})")
        print(f"ABILITY: {self.special}")
        print_separator()

# --- SAVE/LOAD FUNCTIONS (Identical) ---

def save_progress(player, stage):
    save_data = {
        'name': player.name, 'description': player.description, 'hp_formula': player.hp_formula, 'stats': player.stats, 
        'speed': player.speed, 'special': player.special, 'current_hp': player.current_hp, 'game_stage': stage
    }
    with open(SAVE_FILE, 'w') as f:
        json.dump(save_data, f, indent=4)
    type_text(f"\n[💾] **Game Saved.** Current Stage: {stage}.", delay=0.05)

def load_progress():
    if not os.path.exists(SAVE_FILE): return None, None
    with open(SAVE_FILE, 'r') as f: save_data = json.load(f)
    loaded_player = Character(
        name=save_data['name'], description=save_data['description'], hp_formula=save_data['hp_formula'], 
        stats=save_data['stats'], speed=save_data['speed'], special=save_data['special'], current_hp=save_data['current_hp']
    )
    type_text(f"[✅] **Progress Loaded!** Continuing with **{loaded_player.name}** at Stage {save_data['game_stage']}.", delay=0.05)
    return loaded_player, save_data['game_stage']

# --- DATA INITIALIZATION & SELECT CHARACTER (Identical) ---

CHAR_DATA = [
    {"name": "Nerd", "description": "Playing cards with wizards. Smug.", "hp_formula": "D6 + 1", "stats": {"STR": 8, "DEX": 14, "CON": 13, "INT": 17, "WIS": 12, "CHA": 10}, "speed": "30ft (Dash 60ft)", "special": "Eureka (+1d6 to INT checks after seeing result)"},
    {"name": "Ferrari Fan", "description": "Depressed. Muttering about pit stops.", "hp_formula": "D8 + 1", "stats": {"STR": 10, "DEX": 16, "CON": 12, "INT": 14, "WIS": 10, "CHA": 9}, "speed": "35ft (Dash 70ft)", "special": "Flash of the Track (+10ft move bonus action)"},
    {"name": "Let Me Solo Her", "description": "Wearing a jar. Dual wielding katanas.", "hp_formula": "D10 + 2", "stats": {"STR": 15, "DEX": 16, "CON": 14, "INT": 10, "WIS": 12, "CHA": 8}, "speed": "30ft (Dash 60ft)", "special": "One vs. All (+1 AC vs 2+ enemies)"},
    {"name": "Bagr 3000", "description": "Drinking rum through a fuel port. Repairing arm.", "hp_formula": "D12 + 3", "stats": {"STR": 17, "DEX": 12, "CON": 16, "INT": 10, "WIS": 11, "CHA": 7}, "speed": "25ft (Dash 50ft)", "special": "Overclock (Temp HP = Prof x 3)"}
]

def create_new_character(choice_index): return Character(**CHAR_DATA[choice_index])

def select_character():
    print("\nSELECT YOUR CHAMPION:")
    for i, data in enumerate(CHAR_DATA):
        print(f"{i + 1}. **{data['name']}**: {data['description']}")
    while True:
        try:
            choice = input("\nEnter number (1-4): ")
            num_choice = int(choice)
            if 1 <= num_choice <= 4: return create_new_character(num_choice - 1)
            else: print("Invalid choice.")
        except ValueError: print("Please enter a number.")

def intro_scene():
    print_separator(); print("       THE SOLO CAMPAIGN: ARC 1 - THE IGNITION"); print_separator(); time.sleep(1)
    type_text("LOCATION: The Rusty Piston Pub 🍻")
    type_text("The air is thick with oil and spite. Four figures are present, waiting for fate to intervene.")
    type_text("The hero you choose is currently:")
    type_text("➡️ **The Nerd** winning poker.")
    type_text("➡️ **Ferrari Fan** drowning in self-pity. (Status: **[Depressed]**)")
    type_text("➡️ **Bagr 3000** fixing his arm.")
    type_text("➡️ **Let Me Solo Her** demanding a challenge.")
    print_separator()

def encounter_bar_fight(player):
    type_text(f"\n--- Scene 1: The Escalation ---")
    type_text("The **Orc Bouncer** stumbles into **Bagr 3000**, spilling rum and turning his aggression towards **you**, the nearest target.")
    print(f"\n**How does {player.name} react to the Orc's aggression? (DC 12)**")
    print("1. [STRENGTH] Initiate immediate counter-violence."); print("2. [DEXTERITY] Swiftly dodge and find cover.")
    print("3. [INTELLIGENCE] Assess the bar's physics for a tactical advantage."); print("4. [CHARISMA] Attempt to reason with the Orc.")
    choice = input("\nChoose action (1-4): ")
    check_stat = "STR"; 
    if choice == "2": check_stat = "DEX"; 
    elif choice == "3": check_stat = "INT"; 
    elif choice == "4": check_stat = "CHA"
    result, success = player.roll_check(check_stat, dc=12)
    time.sleep(1)
    if success:
        type_text("\n**SUCCESS!** Your decisive move buys a brief moment of chaos.")
        if check_stat == "STR": type_text(f"**{player.name}**'s powerful blow stuns the Orc.")
        elif check_stat == "DEX": type_text(f"**{player.name}** deftly avoids the attack, allowing Bagr 3000 to land a glancing blow on the Orc.")
        type_text("\nThe Orc is temporarily disabled, but the angry patrons rise up. The fight has truly begun!")
    else:
        type_text("\n**FAILURE!** You hesitate.")
        type_text(f"The Orc Bouncer bellows and smashes a chair over **{player.name}**'s back.")
        dmg = roll_die(4) + 1 
        player.current_hp -= dmg
        print(f"**{player.name}** takes **{dmg} damage**! HP: **{player.current_hp}/{player.max_hp}**")
        type_text("The attack draws blood and enrages the surrounding patrons, demanding an escape!")
    return True

def scene_the_escape(player):
    type_text(f"\n--- Scene 2: The Calculated Retreat ---")
    type_text("Let Me Solo Her draws his katanas, roaring a battle cry. Nerd spots the weak back window as the only viable exit.")
    print(f"\n**{player.name} must contribute to the escape. (DC 14)**")
    print("1. [STRENGTH] Shoulder-charge the locked back door, creating a clear path.")
    print("2. [DEX/SPEED] Lead the charge, swiftly vaulting through the window and covering the landing.")
    print("3. [CONSTITUTION] Form a brief shield wall, soaking up enemy fire to ensure the others escape.")
    print("4. [WISDOM] Toss a flash device into the crowd, blinding them for the dash.")
    choice = input("\nChoose escape action (1-4): ")
    check_stat = "STR"; 
    if choice == "2": check_stat = "DEX"; 
    elif choice == "3": check_stat = "CON"; 
    elif choice == "4": check_stat = "WIS"
    result, success = player.roll_check(check_stat, dc=14)
    time.sleep(1)
    if success:
        type_text("\n**CRITICAL SUCCESS!** **{player.name}** executes their part flawlessly.")
        if check_stat == "DEX": type_text(f"**{player.name}**'s speed is incredible; you are the first out, ready to help the others.")
        elif check_stat == "CON": type_text(f"**{player.name}** shrugs off multiple blows, giving the others the precious seconds they need to get out.")
        type_text("\nThe group escapes into the grimy alleyway, leaving behind a ruined pub and a furious mob.")
    else:
        type_text("\n**FUMBLE!** Your action fails, forcing the team to compensate.")
        type_text(f"A stray attack connects during the scramble.")
        dmg = roll_die(6)
        player.current_hp -= dmg
        print(f"**{player.name}** takes **{dmg} damage** from shrapnel! HP: **{player.current_hp}/{player.max_hp}**")
        type_text(f"The others drag **{player.name}** out, barely making the escape, but you are out of the tavern.")
    return True

def scene_the_solo_decision(player):
    print_separator()
    type_text("\n--- Scene 3: The Revelation and The Choice ---")
    type_text("You gather in a dark alley, hidden from the city lights. Bagr 3000's arm still smokes. Nerd runs diagnostics.")
    type_text("NERD: **'There! The impact dislodged a pre-Collapse guidance chip!'**")
    type_text("A **glowing data-chip** is ejected. Nerd slots it into his watch, and a **holographic map** bursts out.")
    type_text("The prize is revealed: **THE GOLDEN TURBOCHARGER OF DESTINY**.")
    type_text(f"LMSH, Ferrari Fan, and Bagr 3000 argue fiercely over who is best suited to lead the quest. But **{player.name}** realizes...")
    type_text("The chip is sitting right on Nerd's wrist. The others are distracted, boasting about their skills.")
    type_text(f"\n**{player.name}**, this quest is too important, and too dangerous, to share. You must seize it.")
    print("Choose your action to take the map and run: (DC 13)")
    print("1. [DEXTERITY] Snatch the chip and sprint before anyone notices.")
    print("2. [INTELLIGENCE] Sabotage Nerd's watch to freeze the map, then grab the chip.")
    print("3. [CHARISMA] Create a convincing, urgent diversion (e.g., 'Look, the Orcs!'), then grab it.")
    choice = input("\nChoose your betrayal (1-3): ")
    check_stat = "DEX"; 
    if choice == "2": check_stat = "INT"; 
    elif choice == "3": check_stat = "CHA"
    result, success = player.roll_check(check_stat, dc=13)
    time.sleep(1)
    
    # FIX: Ensure damage only occurs on FAILURE
    if success:
        type_text("\n**MASTER STROKE!** **{player.name}** executes the betrayal perfectly.")
        if check_stat == "DEX":
            type_text(f"**{player.name}**'s hand moves faster than Ferrari Fan's fastest lap! You snatch the chip before anyone's brain processes the action.")
        elif check_stat == "INT":
            type_text(f"A single, subtle tap on Nerd's watch causes a 'Blue Screen of Death' error. As the screen fries, **{player.name}** grabs the chip.")
        
        type_text(f"**{player.name}** now holds the only key to the Turbocharger. The true solo journey begins.")
        return True
    else:
        type_text("\n**FOILED!** Your attempt is clumsy.")
        type_text("LMSH catches your movement! **'Betrayer!'** He swings a katana, grazing your arm.")
        dmg = roll_die(8) 
        player.current_hp -= dmg
        print(f"**{player.name}** takes **{dmg} damage**! HP: **{player.current_hp}/{player.max_hp}**")
        type_text(f"**{player.name}** scrambles, barely grabbing the chip as you tumble away, leaving your former companions furious.")
        return True

def scene_the_departure(player):
    print_separator()
    type_text("\n--- Scene 4: The Lone Road ---")
    type_text(f"**{player.name}** sprints toward the highway gates, the holographic chip glowing intensely in your hand.")
    type_text("Behind you, you hear the furious shouts of your former companions.")
    type_text("NERD: **'That's intellectual property theft! I'll track his IP address!'**")
    type_text("LMSH: **'He stole my solo challenge! I shall solo the *pursuit*!'**")
    type_text("FERRARI FAN: **'He moved without a strategy! Inexcusable! Inexcusable!** (He starts crying again.)")
    type_text("You burst onto the endless, asphalt highway, the map pointing toward the desolate lands beyond the city limits.")
    type_text("You are now alone, injured, but holding the key to legendary power.")
    print_separator()
    # FIX: Ensure the final text uses the chosen name
    type_text(f"**[ARC 1 COMPLETE]** The Hero, **{player.name}**, has begun their solo journey. Their former companions are now their rivals.")
    print_separator()

# --- MAIN LOOP (Identical) ---

def main():
    player, game_stage = load_progress()
    if player is None:
        game_stage = 0; intro_scene(); player = select_character(); player.display_sheet(); game_stage = 1
    else: player.display_sheet(); time.sleep(1)

    if game_stage == 1:
        type_text("\n**Current Objective:** Survive the Tavern Brawl!"); encounter_bar_fight(player)
        if player.current_hp > 0: game_stage = 2; save_progress(player, game_stage)
        else: type_text("\nYour journey ends violently in the pub."); os.remove(SAVE_FILE); return

    if game_stage == 2:
        type_text("\n**Current Objective:** Escape The Rusty Piston with the others!"); scene_the_escape(player)
        if player.current_hp > 0: game_stage = 3; save_progress(player, game_stage)
        else: type_text("\nYou were captured during the escape. The journey ends."); os.remove(SAVE_FILE); return

    if game_stage == 3:
        type_text("\n**Current Objective:** Steal the map and begin the solo quest!"); scene_the_solo_decision(player)
        if player.current_hp > 0: game_stage = 4; save_progress(player, game_stage)
        else: type_text("\nYou were defeated by your former comrades in the alley. They took the map."); os.remove(SAVE_FILE); return

    if game_stage == 4:
        scene_the_departure(player)
        type_text("\nYour solo path is set. Arc 2 awaits!")

if __name__ == "__main__":
    main()