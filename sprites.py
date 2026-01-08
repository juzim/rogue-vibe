"""Custom sprite creation for Space Invaders game"""

import arcade
from PIL import Image, ImageDraw


def create_player_sprite(level=0):
    """Create a player ship sprite with fantasy/arcade style

    Ship gets bigger and more detailed with higher levels
    """
    base_size = 40
    size = base_size + (level * 6)

    # Create image
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Choose color based on level
    if level >= 6:
        main_color = (255, 215, 0, 255)  # Gold
        accent_color = (255, 255, 0, 255)  # Yellow
    elif level >= 4:
        main_color = (0, 100, 0, 255)  # Dark green
        accent_color = (0, 255, 0, 255)  # Bright green
    elif level >= 2:
        main_color = (0, 200, 0, 255)  # Green
        accent_color = (144, 238, 144, 255)  # Light green
    else:
        main_color = (144, 238, 144, 255)  # Light green
        accent_color = (255, 255, 255, 255)  # White

    # Draw spaceship body (triangle pointing up)
    cx, cy = size // 2, size // 2
    points = [
        (cx, cy - size // 3),  # Top point
        (cx - size // 3, cy + size // 4),  # Bottom left
        (cx + size // 3, cy + size // 4),  # Bottom right
    ]
    draw.polygon(points, fill=main_color)

    # Draw cockpit
    cockpit_size = max(4, size // 8)
    draw.ellipse(
        [cx - cockpit_size, cy - cockpit_size, cx + cockpit_size, cy + cockpit_size],
        fill=accent_color,
    )

    # Draw wings based on level
    if level >= 2:
        wing_points_left = [
            (cx - size // 3, cy),
            (cx - size // 2, cy + size // 6),
            (cx - size // 4, cy + size // 6),
        ]
        wing_points_right = [
            (cx + size // 3, cy),
            (cx + size // 2, cy + size // 6),
            (cx + size // 4, cy + size // 6),
        ]
        draw.polygon(wing_points_left, fill=accent_color)
        draw.polygon(wing_points_right, fill=accent_color)

    # Draw engines based on level
    if level >= 4:
        engine_size = size // 10
        draw.rectangle(
            [
                cx - size // 4 - engine_size,
                cy + size // 4,
                cx - size // 4,
                cy + size // 3,
            ],
            fill=(255, 0, 0, 255),
        )
        draw.rectangle(
            [
                cx + size // 4,
                cy + size // 4,
                cx + size // 4 + engine_size,
                cy + size // 3,
            ],
            fill=(255, 0, 0, 255),
        )

    # Convert to arcade texture
    texture = arcade.Texture(image=img, name=f"player_{level}")
    sprite = arcade.Sprite(scale=1.0)
    sprite.texture = texture
    sprite.textures = [texture]
    return sprite


def create_alien_sprite(alien_type="basic"):
    """Create alien sprite with visual differences by type"""
    size = 30
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2

    # Different colors and shapes per type
    if alien_type == "tank":
        # Tank: Orange/brown, bigger body
        body_color = (255, 140, 0, 255)  # Orange
        draw.rectangle([cx - 12, cy - 10, cx + 12, cy + 10], fill=body_color)
        # Armor plating
        draw.rectangle([cx - 10, cy - 8, cx + 10, cy + 8], fill=(139, 69, 19, 255))
    elif alien_type == "shooter":
        # Shooter: Purple, with gun ports
        body_color = (148, 0, 211, 255)  # Purple
        draw.rectangle([cx - 10, cy - 8, cx + 10, cy + 8], fill=body_color)
        # Gun barrels
        draw.rectangle([cx - 8, cy + 8, cx - 6, cy + 12], fill=(255, 0, 0, 255))
        draw.rectangle([cx + 6, cy + 8, cx + 8, cy + 12], fill=(255, 0, 0, 255))
    elif alien_type == "bouncer":
        # Bouncer: Blue, diamond shape with angle indicators
        body_color = (0, 150, 255, 255)  # Bright blue
        # Diamond body
        draw.polygon(
            [(cx, cy - 10), (cx + 10, cy), (cx, cy + 10), (cx - 10, cy)],
            fill=body_color,
        )
        # Angle indicators (arrows)
        draw.polygon(
            [(cx - 5, cy - 2), (cx - 8, cy), (cx - 5, cy + 2)], fill=(255, 255, 0, 255)
        )
        draw.polygon(
            [(cx + 5, cy - 2), (cx + 8, cy), (cx + 5, cy + 2)], fill=(255, 255, 0, 255)
        )
    else:
        # Basic: Red
        body_color = (255, 0, 0, 255)
        draw.rectangle([cx - 10, cy - 8, cx + 10, cy + 8], fill=body_color)

    # Eyes (all types)
    draw.rectangle([cx - 7, cy - 4, cx - 3, cy], fill=(255, 255, 255, 255))
    draw.rectangle([cx + 3, cy - 4, cx + 7, cy], fill=(255, 255, 255, 255))

    # Antennae (basic and shooter only)
    if alien_type != "tank":
        draw.rectangle([cx - 8, cy - 10, cx - 6, cy - 8], fill=body_color)
        draw.rectangle([cx + 6, cy - 10, cx + 8, cy - 8], fill=body_color)

    # Legs (all types)
    draw.polygon(
        [(cx - 10, cy + 8), (cx - 12, cy + 12), (cx - 8, cy + 12)],
        fill=body_color,
    )
    draw.polygon([(cx, cy + 8), (cx - 2, cy + 12), (cx + 2, cy + 12)], fill=body_color)
    draw.polygon(
        [(cx + 10, cy + 8), (cx + 8, cy + 12), (cx + 12, cy + 12)],
        fill=body_color,
    )

    texture = arcade.Texture(image=img, name=f"alien_{alien_type}")
    sprite = arcade.Sprite(scale=1.0)
    sprite.texture = texture
    sprite.textures = [texture]
    return sprite


def create_boss_sprite(traits=None):
    """Create a boss sprite with visual additions based on traits

    Base is purple, with additions for each trait
    """
    size = 100
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx, cy = size // 2, size // 2

    # Main boss body (hexagon)
    hexagon = [
        (cx, cy - 25),
        (cx + 22, cy - 12),
        (cx + 22, cy + 12),
        (cx, cy + 25),
        (cx - 22, cy + 12),
        (cx - 22, cy - 12),
    ]
    draw.polygon(hexagon, fill=(128, 0, 128, 255))  # Purple

    # Core eye
    draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 0, 255, 255))

    if traits and isinstance(traits, list):
        # Shield trait - add protective barrier
        if "shield" in traits:
            draw.ellipse(
                [cx - 35, cy - 35, cx + 35, cy + 35],
                outline=(0, 255, 255, 200),
                width=3,
            )

        # Laser beam trait - add laser cannons
        if "laser_beam" in traits:
            draw.rectangle([cx - 30, cy - 5, cx - 25, cy + 5], fill=(255, 0, 0, 255))
            draw.rectangle([cx + 25, cy - 5, cx + 30, cy + 5], fill=(255, 0, 0, 255))

        # Rapid fire trait - add multiple gun ports
        if "rapid_fire" in traits:
            for offset in [-15, 0, 15]:
                draw.circle((cx + offset, cy + 20), 3, fill=(255, 255, 0, 255))

        # Teleport trait - add energy rings
        if "teleport" in traits:
            draw.ellipse(
                [cx - 28, cy - 28, cx + 28, cy + 28],
                outline=(255, 255, 0, 150),
                width=2,
            )

        # Rush attack trait - add spikes
        if "rush_attack" in traits:
            draw.polygon(
                [(cx, cy - 30), (cx - 5, cy - 25), (cx + 5, cy - 25)],
                fill=(255, 0, 0, 255),
            )
            draw.polygon(
                [(cx - 25, cy), (cx - 30, cy - 5), (cx - 30, cy + 5)],
                fill=(255, 0, 0, 255),
            )
            draw.polygon(
                [(cx + 25, cy), (cx + 30, cy - 5), (cx + 30, cy + 5)],
                fill=(255, 0, 0, 255),
            )

        # Spread shot trait - add triple barrels
        if "spread_shot" in traits:
            for i in range(3):
                draw.rectangle(
                    [cx - 10 + i * 10, cy + 22, cx - 8 + i * 10, cy + 28],
                    fill=(0, 255, 0, 255),
                )

        # Homing missiles trait - add missile pods
        if "homing_missiles" in traits:
            draw.rectangle([cx - 32, cy - 8, cx - 28, cy + 8], fill=(255, 128, 0, 255))
            draw.rectangle([cx + 28, cy - 8, cx + 32, cy + 8], fill=(255, 128, 0, 255))

        # Minion spawn trait - add spawner ports
        if "minion_spawn" in traits:
            draw.circle((cx - 20, cy - 15), 4, fill=(0, 255, 0, 255))
            draw.circle((cx + 20, cy - 15), 4, fill=(0, 255, 0, 255))

    texture = arcade.Texture(
        image=img, name=f"boss_{'_'.join(traits) if traits else 'base'}"
    )
    sprite = arcade.Sprite(scale=1.0)
    sprite.texture = texture
    sprite.textures = [texture]
    return sprite


def create_powerup_sprite(powerup_type):
    """Create a powerup sprite with distinct shapes"""
    size = 20
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2

    if powerup_type == "spread":
        # Cyan triple arrow
        draw.polygon(
            [(cx - 6, cy), (cx - 6, cy - 6), (cx - 2, cy - 2)], fill=(0, 255, 255, 255)
        )
        draw.polygon(
            [(cx, cy - 8), (cx - 4, cy - 4), (cx + 4, cy - 4)], fill=(0, 255, 255, 255)
        )
        draw.polygon(
            [(cx + 6, cy), (cx + 6, cy - 6), (cx + 2, cy - 2)], fill=(0, 255, 255, 255)
        )
    elif powerup_type == "speed":
        # Orange lightning bolt
        draw.polygon(
            [
                (cx + 2, cy - 8),
                (cx - 2, cy),
                (cx + 2, cy),
                (cx - 2, cy + 8),
                (cx + 6, cy - 2),
                (cx, cy - 2),
            ],
            fill=(255, 165, 0, 255),
        )
    elif powerup_type == "multi" or powerup_type == "count":
        # Yellow bullets/dots (representing multiple bullets)
        draw.circle((cx - 5, cy), 3, fill=(255, 255, 0, 255))
        draw.circle((cx, cy - 3), 3, fill=(255, 255, 0, 255))
        draw.circle((cx + 5, cy), 3, fill=(255, 255, 0, 255))
    elif powerup_type == "coin":
        # Gold coin
        draw.circle((cx, cy), 7, fill=(255, 215, 0, 255))
        draw.circle((cx, cy), 5, fill=(255, 255, 0, 255))
        # Add $ symbol or C
        draw.text((cx - 3, cy - 4), "C", fill=(0, 0, 0, 255))

    # Add glowing border
    draw.ellipse([1, 1, size - 2, size - 2], outline=(255, 255, 255, 200), width=2)

    texture = arcade.Texture(image=img, name=f"powerup_{powerup_type}")
    sprite = arcade.Sprite(scale=1.0)
    sprite.texture = texture
    sprite.textures = [texture]
    return sprite


def create_bullet_sprite(is_enemy=False, is_homing=False, is_inverted=False):
    """Create bullet sprites with distinct shapes"""
    if is_enemy:
        if is_inverted:
            # Inverted bullet - purple/magenta swirl
            size = 12
            img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            cx, cy = size // 2, size // 2
            # Outer purple circle
            draw.circle((cx, cy), 5, fill=(138, 43, 226, 255))  # Blue-violet
            # Inner magenta spiral effect
            draw.circle((cx - 1, cy - 1), 3, fill=(255, 0, 255, 255))  # Magenta
            # White core
            draw.circle((cx, cy), 1, fill=(255, 255, 255, 255))
        elif is_homing:
            # Homing missile - diamond shape
            size = 12
            img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            cx, cy = size // 2, size // 2
            draw.polygon(
                [(cx, cy - 5), (cx + 4, cy), (cx, cy + 5), (cx - 4, cy)],
                fill=(255, 192, 203, 255),
            )
            draw.circle((cx, cy), 2, fill=(255, 255, 255, 255))
        else:
            # Enemy bullet - circle
            size = 8
            img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            draw.circle((size // 2, size // 2), size // 2 - 1, fill=(255, 0, 0, 255))
    else:
        # Player bullet - elongated yellow
        size = 12
        img = Image.new("RGBA", (6, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.rectangle([1, 0, 5, size], fill=(255, 255, 0, 255))
        draw.ellipse([0, 0, 6, 4], fill=(255, 255, 255, 255))

    texture = arcade.Texture(
        image=img,
        name=f"bullet_{'enemy' if is_enemy else 'player'}_{'homing' if is_homing else 'normal'}",
    )
    sprite = arcade.Sprite(scale=1.0)
    sprite.texture = texture
    sprite.textures = [texture]
    return sprite


def create_shopkeeper_sprite(shopkeeper_name, animation_frame=0):
    """Create animated shopkeeper sprites - 5 unique characters"""
    size_w, size_h = 120, 140
    img = Image.new("RGBA", (size_w, size_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = size_w // 2, size_h // 2

    # Bobbing animation (2 pixel up/down)
    bob_offset = 2 if animation_frame % 60 < 30 else 0

    if shopkeeper_name == "zara":
        # Zara the Cosmic Merchant - Cyan alien with 4 arms
        # Body - teardrop shape
        body_color = (0, 255, 255, 255)  # Cyan
        draw.ellipse(
            [cx - 25, cy - 20 + bob_offset, cx + 25, cy + 30 + bob_offset],
            fill=body_color,
        )

        # 4 Arms
        arm_color = (0, 200, 200, 255)
        # Top arms - holding coins
        draw.rectangle(
            [cx - 40, cy - 10 + bob_offset, cx - 25, cy + bob_offset], fill=arm_color
        )
        draw.rectangle(
            [cx + 25, cy - 10 + bob_offset, cx + 40, cy + bob_offset], fill=arm_color
        )
        # Bottom arms - gesturing
        draw.rectangle(
            [cx - 40, cy + 10 + bob_offset, cx - 25, cy + 20 + bob_offset],
            fill=arm_color,
        )
        draw.rectangle(
            [cx + 25, cy + 10 + bob_offset, cx + 40, cy + 20 + bob_offset],
            fill=arm_color,
        )

        # Coins in hands
        draw.ellipse(
            [cx - 45, cy - 12 + bob_offset, cx - 38, cy - 5 + bob_offset],
            fill=(255, 215, 0, 255),
        )
        draw.ellipse(
            [cx + 38, cy - 12 + bob_offset, cx + 45, cy - 5 + bob_offset],
            fill=(255, 215, 0, 255),
        )

        # Eyes - large with cyan sparkle
        draw.ellipse(
            [cx - 15, cy - 10 + bob_offset, cx - 5, cy + bob_offset],
            fill=(255, 255, 255, 255),
        )
        draw.ellipse(
            [cx + 5, cy - 10 + bob_offset, cx + 15, cy + bob_offset],
            fill=(255, 255, 255, 255),
        )
        draw.ellipse(
            [cx - 12, cy - 7 + bob_offset, cx - 8, cy - 3 + bob_offset],
            fill=(0, 0, 0, 255),
        )
        draw.ellipse(
            [cx + 8, cy - 7 + bob_offset, cx + 12, cy - 3 + bob_offset],
            fill=(0, 0, 0, 255),
        )
        # Sparkles
        draw.ellipse(
            [cx - 10, cy - 8 + bob_offset, cx - 9, cy - 7 + bob_offset],
            fill=(0, 255, 255, 255),
        )
        draw.ellipse(
            [cx + 9, cy - 8 + bob_offset, cx + 10, cy - 7 + bob_offset],
            fill=(0, 255, 255, 255),
        )

        # Merchant hat
        hat_color = (138, 43, 226, 255)  # Purple
        draw.polygon(
            [
                (cx - 20, cy - 20 + bob_offset),
                (cx, cy - 35 + bob_offset),
                (cx + 20, cy - 20 + bob_offset),
            ],
            fill=hat_color,
        )
        draw.rectangle(
            [cx - 22, cy - 22 + bob_offset, cx + 22, cy - 18 + bob_offset],
            fill=(255, 215, 0, 255),
        )  # Gold band

        # Counter
        draw.rectangle(
            [cx - 50, cy + 40, cx + 50, cy + 55], fill=(139, 69, 19, 255)
        )  # Brown wood
        draw.rectangle(
            [cx - 48, cy + 42, cx + 48, cy + 53], fill=(160, 82, 45, 255)
        )  # Lighter wood

    elif shopkeeper_name == "blorp":
        # Blorp the Tentacled Trader - Purple octopus with monocle
        body_color = (155, 89, 182, 255)  # Purple
        draw.ellipse(
            [cx - 30, cy - 25 + bob_offset, cx + 30, cy + 25 + bob_offset],
            fill=body_color,
        )

        # 8 tentacles (simplified as 4 pairs)
        tentacle_color = (128, 0, 128, 255)
        for i in range(-3, 4, 2):
            x_offset = i * 12
            draw.ellipse(
                [cx + x_offset - 4, cy + 20 + bob_offset, cx + x_offset + 4, cy + 50],
                fill=tentacle_color,
            )

        # Bow tie
        draw.polygon(
            [
                (cx - 10, cy + 5 + bob_offset),
                (cx - 5, cy + 10 + bob_offset),
                (cx - 10, cy + 15 + bob_offset),
            ],
            fill=(0, 0, 0, 255),
        )
        draw.polygon(
            [
                (cx + 10, cy + 5 + bob_offset),
                (cx + 5, cy + 10 + bob_offset),
                (cx + 10, cy + 15 + bob_offset),
            ],
            fill=(0, 0, 0, 255),
        )
        draw.rectangle(
            [cx - 5, cy + 8 + bob_offset, cx + 5, cy + 12 + bob_offset],
            fill=(0, 0, 0, 255),
        )

        # Eyes
        draw.ellipse(
            [cx - 18, cy - 12 + bob_offset, cx - 8, cy - 2 + bob_offset],
            fill=(255, 255, 255, 255),
        )
        draw.ellipse(
            [cx + 8, cy - 12 + bob_offset, cx + 18, cy - 2 + bob_offset],
            fill=(255, 255, 255, 255),
        )
        draw.ellipse(
            [cx - 15, cy - 9 + bob_offset, cx - 11, cy - 5 + bob_offset],
            fill=(0, 0, 0, 255),
        )
        draw.ellipse(
            [cx + 11, cy - 9 + bob_offset, cx + 15, cy - 5 + bob_offset],
            fill=(0, 0, 0, 255),
        )

        # Monocle (over right eye)
        draw.ellipse(
            [cx + 6, cy - 14 + bob_offset, cx + 20, cy + bob_offset],
            outline=(255, 215, 0, 255),
            width=2,
        )
        draw.line(
            [(cx + 20, cy - 7 + bob_offset), (cx + 28, cy - 7 + bob_offset)],
            fill=(255, 215, 0, 255),
            width=2,
        )

        # Marble counter
        draw.rectangle([cx - 50, cy + 40, cx + 50, cy + 55], fill=(230, 230, 250, 255))

    elif shopkeeper_name == "gleep":
        # Gleep the Tiny Tyrant - Small green alien on tall stool
        alien_y = cy - 15 + bob_offset  # Higher up on stool

        # Small alien body
        alien_color = (0, 255, 0, 255)  # Lime green
        draw.ellipse([cx - 12, alien_y - 8, cx + 12, alien_y + 12], fill=alien_color)

        # Arms crossed (sassy)
        arm_color = (0, 200, 0, 255)
        draw.rectangle([cx - 18, alien_y, cx - 12, alien_y + 8], fill=arm_color)
        draw.rectangle([cx + 12, alien_y, cx + 18, alien_y + 8], fill=arm_color)

        # Half-lidded eyes (unimpressed)
        draw.ellipse(
            [cx - 8, alien_y - 4, cx - 2, alien_y + 2], fill=(255, 255, 255, 255)
        )
        draw.ellipse(
            [cx + 2, alien_y - 4, cx + 8, alien_y + 2], fill=(255, 255, 255, 255)
        )
        draw.ellipse([cx - 6, alien_y - 1, cx - 4, alien_y + 1], fill=(0, 0, 0, 255))
        draw.ellipse([cx + 4, alien_y - 1, cx + 6, alien_y + 1], fill=(0, 0, 0, 255))
        # Half-closed lids
        draw.rectangle([cx - 8, alien_y - 4, cx - 2, alien_y - 2], fill=alien_color)
        draw.rectangle([cx + 2, alien_y - 4, cx + 8, alien_y - 2], fill=alien_color)

        # Tall stool
        stool_color = (139, 69, 19, 255)
        draw.rectangle(
            [cx - 15, alien_y + 12, cx + 15, cy + 35], fill=stool_color
        )  # Seat
        draw.rectangle([cx - 3, cy + 35, cx + 3, cy + 50], fill=stool_color)  # Leg

        # Counter (too tall for Gleep)
        draw.rectangle([cx - 50, cy + 40, cx + 50, cy + 55], fill=(139, 69, 19, 255))

    elif shopkeeper_name == "xylara":
        # Xylara the Mysterious - Hooded figure with glowing eyes
        # Robe/cloak
        robe_color = (75, 0, 130, 255)  # Indigo
        draw.polygon(
            [
                (cx - 35, cy + 40),
                (cx - 30, cy - 30 + bob_offset),
                (cx + 30, cy - 30 + bob_offset),
                (cx + 35, cy + 40),
            ],
            fill=robe_color,
        )

        # Hood
        draw.ellipse(
            [cx - 30, cy - 35 + bob_offset, cx + 30, cy - 5 + bob_offset],
            fill=robe_color,
        )
        draw.polygon(
            [
                (cx - 30, cy - 20 + bob_offset),
                (cx, cy - 40 + bob_offset),
                (cx + 30, cy - 20 + bob_offset),
            ],
            fill=robe_color,
        )

        # Glowing eyes (cyan orbs)
        draw.ellipse(
            [cx - 15, cy - 18 + bob_offset, cx - 5, cy - 8 + bob_offset],
            fill=(0, 255, 255, 255),
        )
        draw.ellipse(
            [cx + 5, cy - 18 + bob_offset, cx + 15, cy - 8 + bob_offset],
            fill=(0, 255, 255, 255),
        )
        # Glow effect
        draw.ellipse(
            [cx - 17, cy - 20 + bob_offset, cx - 3, cy - 6 + bob_offset],
            fill=(0, 255, 255, 50),
        )
        draw.ellipse(
            [cx + 3, cy - 20 + bob_offset, cx + 17, cy - 6 + bob_offset],
            fill=(0, 255, 255, 50),
        )

        # Staff with powerup symbols
        staff_color = (139, 69, 19, 255)
        draw.rectangle(
            [cx - 35, cy - 30 + bob_offset, cx - 32, cy + 30], fill=staff_color
        )
        # Orb on top
        draw.ellipse(
            [cx - 40, cy - 38 + bob_offset, cx - 27, cy - 25 + bob_offset],
            fill=(138, 43, 226, 255),
        )
        draw.ellipse(
            [cx - 37, cy - 35 + bob_offset, cx - 30, cy - 28 + bob_offset],
            fill=(255, 255, 255, 100),
        )

        # Stone altar counter with runes
        draw.rectangle([cx - 50, cy + 40, cx + 50, cy + 55], fill=(105, 105, 105, 255))
        # Mystical runes
        draw.line(
            [(cx - 20, cy + 47), (cx - 15, cy + 47)], fill=(0, 255, 255, 255), width=2
        )
        draw.line([(cx, cy + 47), (cx + 5, cy + 47)], fill=(0, 255, 255, 255), width=2)
        draw.line(
            [(cx + 20, cy + 47), (cx + 25, cy + 47)], fill=(0, 255, 255, 255), width=2
        )

    elif shopkeeper_name == "boltz":
        # Boltz the RoboMerchant - Friendly robot with antenna
        robot_color = (192, 192, 192, 255)  # Silver

        # Body (boxy)
        draw.rectangle(
            [cx - 25, cy - 20 + bob_offset, cx + 25, cy + 25 + bob_offset],
            fill=robot_color,
        )
        draw.rectangle(
            [cx - 23, cy - 18 + bob_offset, cx + 23, cy + 23 + bob_offset],
            fill=(211, 211, 211, 255),
        )

        # Head
        draw.rectangle(
            [cx - 20, cy - 35 + bob_offset, cx + 20, cy - 20 + bob_offset],
            fill=robot_color,
        )

        # LED eyes (^_^ face)
        screen_color = (0, 200, 255, 255)
        draw.line(
            [(cx - 12, cy - 30 + bob_offset), (cx - 8, cy - 27 + bob_offset)],
            fill=screen_color,
            width=2,
        )
        draw.line(
            [(cx - 8, cy - 27 + bob_offset), (cx - 4, cy - 30 + bob_offset)],
            fill=screen_color,
            width=2,
        )
        draw.line(
            [(cx + 4, cy - 30 + bob_offset), (cx + 8, cy - 27 + bob_offset)],
            fill=screen_color,
            width=2,
        )
        draw.line(
            [(cx + 8, cy - 27 + bob_offset), (cx + 12, cy - 30 + bob_offset)],
            fill=screen_color,
            width=2,
        )
        # Smile
        draw.arc(
            [cx - 8, cy - 24 + bob_offset, cx + 8, cy - 20 + bob_offset],
            0,
            180,
            fill=screen_color,
            width=2,
        )

        # Antenna with spinning coin
        draw.rectangle(
            [cx - 1, cy - 40 + bob_offset, cx + 1, cy - 35 + bob_offset],
            fill=robot_color,
        )
        # Coin (rotates based on frame)
        coin_rotation = (animation_frame // 10) % 4
        if coin_rotation in [0, 2]:
            draw.ellipse(
                [cx - 5, cy - 48 + bob_offset, cx + 5, cy - 38 + bob_offset],
                fill=(255, 215, 0, 255),
            )
        else:
            draw.ellipse(
                [cx - 2, cy - 48 + bob_offset, cx + 2, cy - 38 + bob_offset],
                fill=(255, 215, 0, 255),
            )

        # Mechanical arms with springs
        arm_color = (169, 169, 169, 255)
        draw.rectangle(
            [cx - 35, cy + bob_offset, cx - 25, cy + 10 + bob_offset], fill=arm_color
        )
        draw.rectangle(
            [cx + 25, cy + bob_offset, cx + 35, cy + 10 + bob_offset], fill=arm_color
        )
        # Spring joints (zigzag)
        for i in range(5):
            y = cy - 5 + i * 2 + bob_offset
            x_off = 2 if i % 2 == 0 else -2
            draw.line(
                [(cx - 30 + x_off, y), (cx - 30 - x_off, y + 2)],
                fill=(100, 100, 100, 255),
                width=1,
            )
            draw.line(
                [(cx + 30 + x_off, y), (cx + 30 - x_off, y + 2)],
                fill=(100, 100, 100, 255),
                width=1,
            )

        # Metallic counter with digital display
        draw.rectangle([cx - 50, cy + 40, cx + 50, cy + 55], fill=(80, 80, 80, 255))
        draw.rectangle([cx - 40, cy + 43, cx + 40, cy + 52], fill=(0, 0, 0, 255))
        # Digital numbers
        draw.text((cx - 10, cy + 43), "SHOP", fill=(0, 255, 0, 255))

    texture = arcade.Texture(
        image=img, name=f"shopkeeper_{shopkeeper_name}_frame{animation_frame}"
    )
    sprite = arcade.Sprite(scale=1.0)
    sprite.texture = texture
    sprite.textures = [texture]
    return sprite
