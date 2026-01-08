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


def create_bullet_sprite(is_enemy=False, is_homing=False):
    """Create bullet sprites with distinct shapes"""
    if is_enemy:
        if is_homing:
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
