"""
Shared visual effects library for brilliant chess move YouTube Shorts.

This module provides reusable visual effect functions for creating engaging,
scroll-stopping chess content with dramatic reveals and attention-grabbing animations.
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import math
import numpy as np
from typing import Tuple, List, Optional
import chess
import chess.svg
import cairosvg
import io


# Standard video configuration
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
CHESS_BOARD_SIZE = 1080


def load_fonts():
    """Load fonts for text rendering with fallback to default."""
    try:
        font_huge = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 120)
        font_title = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 90)
        font_subtitle = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 60)
        font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 80)
        font_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 50)
        font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
        return {
            'huge': font_huge,
            'title': font_title,
            'subtitle': font_subtitle,
            'large': font_large,
            'medium': font_medium,
            'small': font_small
        }
    except:
        default = ImageFont.load_default()
        return {
            'huge': default,
            'title': default,
            'subtitle': default,
            'large': default,
            'medium': default,
            'small': default
        }


def add_glow_effect(img: Image.Image, glow_color: Tuple[int, int, int] = (255, 215, 0),
                     intensity: float = 0.5) -> Image.Image:
    """
    Add a glowing effect around the image.

    Args:
        img: Input image
        glow_color: RGB color for the glow
        intensity: Glow intensity (0-1)

    Returns:
        Image with glow effect
    """
    # Create a glow layer
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)

    # Draw multiple layers of glow with decreasing opacity
    for i in range(20, 0, -2):
        alpha = int(255 * intensity * (i / 20))
        color = (*glow_color, alpha)
        glow_draw.rectangle([i, i, img.width - i, img.height - i],
                           outline=color, width=2)

    # Blur the glow
    glow = glow.filter(ImageFilter.GaussianBlur(radius=10))

    # Composite with original
    result = Image.alpha_composite(img.convert('RGBA'), glow)
    return result


def add_highlight_border(img: Image.Image, border_color: Tuple[int, int, int] = (255, 215, 0),
                         border_width: int = 8) -> Image.Image:
    """
    Add a highlighted border around the image.

    Args:
        img: Input image
        border_color: RGB color for the border
        border_width: Width of the border in pixels

    Returns:
        Image with highlighted border
    """
    # Create new image with space for border
    bordered = Image.new('RGB',
                        (img.width + border_width * 2, img.height + border_width * 2),
                        border_color)
    bordered.paste(img, (border_width, border_width))
    return bordered


def create_pulsing_effect(base_scale: float, frame: int, total_frames: int,
                         pulse_range: float = 0.1) -> float:
    """
    Calculate scale factor for pulsing animation.

    Args:
        base_scale: Base scale factor (1.0 = original size)
        frame: Current frame number
        total_frames: Total frames in the pulse cycle
        pulse_range: How much to pulse (0.1 = 10% size variation)

    Returns:
        Scale factor for current frame
    """
    progress = (frame % total_frames) / total_frames
    pulse = math.sin(progress * 2 * math.pi) * pulse_range
    return base_scale + pulse


def draw_arrow(draw: ImageDraw.Draw, start: Tuple[int, int], end: Tuple[int, int],
               color: Tuple[int, int, int] = (255, 215, 0), width: int = 20,
               arrow_size: int = 40):
    """
    Draw an arrow from start to end point with a sharp, prominent arrowhead.

    Args:
        draw: ImageDraw object
        start: Starting (x, y) coordinates
        end: Ending (x, y) coordinates
        color: Arrow color
        width: Arrow line width
        arrow_size: Size of the arrowhead
    """
    # Calculate arrow direction
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.sqrt(dx * dx + dy * dy)

    if length == 0:
        return

    angle = math.atan2(dy, dx)

    # Shorten the line so arrowhead sits cleanly at the end
    line_end_x = end[0] - (arrow_size * 0.6) * math.cos(angle)
    line_end_y = end[1] - (arrow_size * 0.6) * math.sin(angle)

    # Draw the main line
    draw.line([start, (line_end_x, line_end_y)], fill=color, width=width)

    # Calculate arrowhead points (sharper angle for better point)
    arrow_angle = math.pi / 5  # 36 degrees for sharper point

    # Left wing of arrowhead
    left_x = end[0] - arrow_size * math.cos(angle - arrow_angle)
    left_y = end[1] - arrow_size * math.sin(angle - arrow_angle)

    # Right wing of arrowhead
    right_x = end[0] - arrow_size * math.cos(angle + arrow_angle)
    right_y = end[1] - arrow_size * math.sin(angle + arrow_angle)

    # Draw filled arrowhead triangle
    draw.polygon([end, (left_x, left_y), (right_x, right_y)], fill=color)

    # Add outline to arrowhead for extra definition
    draw.polygon([end, (left_x, left_y), (right_x, right_y)], outline=(0, 0, 0), width=2)


def create_explosion_particles(center: Tuple[int, int], frame: int, total_frames: int,
                               num_particles: int = 12) -> List[Tuple[int, int, int]]:
    """
    Generate particle positions for explosion effect.

    Args:
        center: Center point (x, y) of explosion
        frame: Current frame number
        total_frames: Total frames for explosion animation
        num_particles: Number of particles

    Returns:
        List of (x, y, size) tuples for each particle
    """
    particles = []
    progress = frame / total_frames

    for i in range(num_particles):
        angle = (2 * math.pi * i) / num_particles
        distance = 100 * progress  # Particles move outward
        x = center[0] + int(distance * math.cos(angle))
        y = center[1] + int(distance * math.sin(angle))
        # Particles shrink as they move out
        size = int(20 * (1 - progress))
        particles.append((x, y, size))

    return particles


def draw_explosion(draw: ImageDraw.Draw, center: Tuple[int, int], frame: int,
                   total_frames: int, color: Tuple[int, int, int] = (255, 100, 0)):
    """
    Draw an explosion effect at the specified center.

    Args:
        draw: ImageDraw object
        center: Center point (x, y) of explosion
        frame: Current frame number
        total_frames: Total frames for explosion
        color: Explosion color
    """
    particles = create_explosion_particles(center, frame, total_frames)

    for x, y, size in particles:
        if size > 0:
            # Draw particle with fading alpha
            alpha = int(255 * (1 - frame / total_frames))
            draw.ellipse([x - size, y - size, x + size, y + size],
                        fill=(*color, alpha))


def draw_star(draw: ImageDraw.Draw, center: Tuple[int, int], size: int = 50,
              color: Tuple[int, int, int] = (255, 215, 0), points: int = 5):
    """
    Draw a star shape.

    Args:
        draw: ImageDraw object
        center: Center point (x, y) of star
        size: Size of the star
        color: Star color
        points: Number of star points
    """
    outer_radius = size
    inner_radius = size * 0.4

    star_points = []
    for i in range(points * 2):
        angle = (math.pi / points) * i - math.pi / 2
        radius = outer_radius if i % 2 == 0 else inner_radius
        x = center[0] + int(radius * math.cos(angle))
        y = center[1] + int(radius * math.sin(angle))
        star_points.append((x, y))

    draw.polygon(star_points, fill=color)


def add_text_with_outline(draw: ImageDraw.Draw, position: Tuple[int, int], text: str,
                          font: ImageFont.FreeTypeFont, fill_color: Tuple[int, int, int] = (255, 255, 255),
                          outline_color: Tuple[int, int, int] = (0, 0, 0),
                          outline_width: int = 3) -> Tuple[int, int]:
    """
    Draw text with an outline for better visibility.

    Args:
        draw: ImageDraw object
        position: (x, y) position for text
        text: Text to draw
        font: Font to use
        fill_color: Text color
        outline_color: Outline color
        outline_width: Outline thickness

    Returns:
        Text bounding box (width, height)
    """
    x, y = position

    # Draw outline
    for adj_x in range(-outline_width, outline_width + 1):
        for adj_y in range(-outline_width, outline_width + 1):
            if adj_x != 0 or adj_y != 0:
                draw.text((x + adj_x, y + adj_y), text, font=font, fill=outline_color)

    # Draw main text
    draw.text((x, y), text, font=font, fill=fill_color)

    # Get text size
    bbox = draw.textbbox((x, y), text, font=font)
    return (bbox[2] - bbox[0], bbox[3] - bbox[1])


def create_fade_effect(alpha: float) -> int:
    """
    Convert fade progress (0-1) to alpha value (0-255).

    Args:
        alpha: Fade progress (0 = transparent, 1 = opaque)

    Returns:
        Alpha value (0-255)
    """
    return int(max(0, min(255, alpha * 255)))


def get_square_center(square: chess.Square, board_size: int = CHESS_BOARD_SIZE,
                      board_offset: Tuple[int, int] = (0, 0),
                      flipped: bool = False) -> Tuple[int, int]:
    """
    Get pixel coordinates for the center of a chess square.

    Args:
        square: Chess square (0-63)
        board_size: Size of the chess board in pixels
        board_offset: (x, y) offset of board on canvas
        flipped: Whether board is flipped (black perspective)

    Returns:
        (x, y) pixel coordinates of square center
    """
    square_size = board_size / 8
    file = chess.square_file(square)
    rank = chess.square_rank(square)

    if flipped:
        file = 7 - file
        rank = 7 - rank

    x = board_offset[0] + int((file + 0.5) * square_size)
    y = board_offset[1] + int((7 - rank + 0.5) * square_size)

    return (x, y)


def render_chess_board(fen: str, move: Optional[str] = None,
                       highlight_squares: Optional[List[chess.Square]] = None,
                       size: int = CHESS_BOARD_SIZE) -> Image.Image:
    """
    Render a chess board from FEN with optional highlighting.

    Args:
        fen: FEN string for board position
        move: UCI move to highlight (e.g., 'e2e4')
        highlight_squares: List of squares to highlight
        size: Size of the board image in pixels

    Returns:
        PIL Image of the chess board
    """
    board = chess.Board(fen)

    # Build highlight dictionary
    squares = None
    if move:
        try:
            m = chess.Move.from_uci(move)
            # Only highlight the destination square, not the origin
            squares = {m.to_square: "#FFD70088"}
        except:
            pass
    elif highlight_squares:
        squares = {sq: "#FFD70088" for sq in highlight_squares}

    # Generate SVG without coordinates for perfect alignment
    svg_data = chess.svg.board(board, size=size, squares=squares, coordinates=False)

    # Convert SVG to PNG
    png_data = cairosvg.svg2png(bytestring=svg_data.encode('utf-8'))

    # Load as PIL Image
    img = Image.open(io.BytesIO(png_data))

    return img


def create_zoom_effect(img: Image.Image, zoom_factor: float,
                       center: Optional[Tuple[int, int]] = None) -> Image.Image:
    """
    Create a zoom effect on an image.

    Args:
        img: Input image
        zoom_factor: Zoom level (1.0 = no zoom, 2.0 = 2x zoom)
        center: Center point for zoom, defaults to image center

    Returns:
        Zoomed image
    """
    if center is None:
        center = (img.width // 2, img.height // 2)

    # Calculate crop box for zoom
    crop_width = int(img.width / zoom_factor)
    crop_height = int(img.height / zoom_factor)

    left = center[0] - crop_width // 2
    top = center[1] - crop_height // 2
    right = left + crop_width
    bottom = top + crop_height

    # Ensure crop box is within image bounds
    left = max(0, min(img.width - crop_width, left))
    top = max(0, min(img.height - crop_height, top))
    right = left + crop_width
    bottom = top + crop_height

    # Crop and resize
    cropped = img.crop((left, top, right, bottom))
    zoomed = cropped.resize((img.width, img.height), Image.Resampling.LANCZOS)

    return zoomed


def apply_color_tint(img: Image.Image, color: Tuple[int, int, int],
                     intensity: float = 0.3) -> Image.Image:
    """
    Apply a color tint to an image.

    Args:
        img: Input image
        color: RGB color for tint
        intensity: Tint intensity (0-1)

    Returns:
        Tinted image
    """
    # Create tint layer
    tint = Image.new('RGB', img.size, color)

    # Convert to RGBA for alpha blending
    img_rgba = img.convert('RGBA')
    tint_rgba = tint.convert('RGBA')

    # Blend
    blended = Image.blend(img_rgba, tint_rgba, intensity)

    return blended.convert('RGB')


def create_text_animation_frame(text: str, frame: int, total_frames: int,
                                animation_type: str = 'fade',
                                font: ImageFont.FreeTypeFont = None) -> Tuple[str, int]:
    """
    Create an animated text effect.

    Args:
        text: Text to animate
        frame: Current frame number
        total_frames: Total frames for animation
        animation_type: Type of animation ('fade', 'slide', 'type')
        font: Font for text (used for size calculations)

    Returns:
        (display_text, alpha) tuple
    """
    progress = frame / total_frames

    if animation_type == 'fade':
        return (text, create_fade_effect(progress))

    elif animation_type == 'type':
        # Typewriter effect
        chars_to_show = int(len(text) * progress)
        return (text[:chars_to_show], 255)

    elif animation_type == 'slide':
        # Slide in from right
        return (text, 255)  # Position calculated separately

    else:
        return (text, 255)


def add_vignette(img: Image.Image, intensity: float = 0.5) -> Image.Image:
    """
    Add a vignette (darkened edges) effect to an image.

    Args:
        img: Input image
        intensity: Vignette intensity (0-1)

    Returns:
        Image with vignette effect
    """
    # Create radial gradient mask
    width, height = img.size
    mask = Image.new('L', (width, height), 0)
    draw = ImageDraw.Draw(mask)

    # Calculate center and radius
    center_x, center_y = width // 2, height // 2
    max_radius = math.sqrt(center_x**2 + center_y**2)

    # Draw gradient circles
    for r in range(int(max_radius), 0, -5):
        alpha = int(255 * (r / max_radius))
        draw.ellipse(
            [center_x - r, center_y - r, center_x + r, center_y + r],
            fill=alpha
        )

    # Apply mask to darken edges
    vignette = Image.new('RGB', img.size, (0, 0, 0))
    result = Image.composite(img, vignette, mask)

    # Blend with original based on intensity
    return Image.blend(img, result, intensity)


def draw_countdown_timer(draw: ImageDraw.Draw, position: Tuple[int, int],
                        seconds: int, font: ImageFont.FreeTypeFont,
                        color: Tuple[int, int, int] = (255, 107, 107)):
    """
    Draw a countdown timer with visual emphasis.

    Args:
        draw: ImageDraw object
        position: (x, y) position for timer
        seconds: Seconds remaining
        font: Font for timer
        color: Timer color
    """
    timer_text = str(seconds)

    # Add circular background
    bbox = draw.textbbox(position, timer_text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # Draw circle background
    circle_radius = max(text_width, text_height) // 2 + 20
    circle_center = (position[0] + text_width // 2, position[1] + text_height // 2)

    draw.ellipse(
        [circle_center[0] - circle_radius, circle_center[1] - circle_radius,
         circle_center[0] + circle_radius, circle_center[1] + circle_radius],
        fill=(0, 0, 0, 180),
        outline=color,
        width=5
    )

    # Draw text with outline
    add_text_with_outline(draw, position, timer_text, font,
                         fill_color=color, outline_color=(0, 0, 0), outline_width=4)


def apply_screen_shake(img: Image.Image, intensity: int = 15) -> Image.Image:
    """
    Apply screen shake effect by randomly offsetting the image.

    Args:
        img: Input image
        intensity: Maximum pixel offset in any direction (default: 15)

    Returns:
        Shaken image
    """
    import random

    # Random offset
    offset_x = random.randint(-intensity, intensity)
    offset_y = random.randint(-intensity, intensity)

    # Create new canvas
    canvas = Image.new('RGB', img.size, color='#0a0a0a')

    # Paste image with offset
    canvas.paste(img, (offset_x, offset_y))

    return canvas


def add_flash_overlay(img: Image.Image, color: Tuple[int, int, int] = (255, 255, 255),
                     intensity: float = 0.6) -> Image.Image:
    """
    Add a full-screen flash overlay effect.

    Args:
        img: Input image
        color: RGB color for flash
        intensity: Flash intensity (0-1, where 1 = completely white/colored)

    Returns:
        Image with flash overlay
    """
    # Create flash layer
    flash = Image.new('RGBA', img.size, (*color, int(255 * intensity)))

    # Composite with original
    img_rgba = img.convert('RGBA')
    result = Image.alpha_composite(img_rgba, flash)

    return result.convert('RGB')


def draw_massive_explosion(draw: ImageDraw.Draw, center: Tuple[int, int], frame: int,
                          total_frames: int, num_particles: int = 30,
                          max_distance: int = 150, color: Tuple[int, int, int] = (255, 100, 0),
                          secondary_color: Optional[Tuple[int, int, int]] = None):
    """
    Draw a MASSIVE explosion effect with tons of particles.

    Args:
        draw: ImageDraw object
        center: Center point (x, y) of explosion
        frame: Current frame number
        total_frames: Total frames for explosion
        num_particles: Number of particles (default: 30, way more than standard 12)
        max_distance: Maximum distance particles travel
        color: Primary explosion color
        secondary_color: Optional secondary color for variety
    """
    import random

    progress = frame / total_frames

    if secondary_color is None:
        secondary_color = (255, 215, 0)  # Gold

    # Draw multiple particle types
    for i in range(num_particles):
        angle = (2 * math.pi * i) / num_particles + random.uniform(-0.2, 0.2)
        distance = max_distance * progress * random.uniform(0.7, 1.3)

        x = center[0] + int(distance * math.cos(angle))
        y = center[1] + int(distance * math.sin(angle))

        # Larger particles that shrink
        base_size = random.randint(25, 50)
        size = int(base_size * (1 - progress * 0.7))

        if size > 3:
            # Alternate colors for variety
            particle_color = color if i % 2 == 0 else secondary_color
            alpha = int(255 * (1 - progress))

            # Draw particle with glow
            draw.ellipse([x - size, y - size, x + size, y + size],
                        fill=(*particle_color, alpha))

            # Add glow around particle
            glow_size = size + 5
            draw.ellipse([x - glow_size, y - glow_size, x + glow_size, y + glow_size],
                        fill=(*particle_color, alpha // 2))

    # Central explosion glow (bigger and brighter)
    central_glow_size = int(120 * (1 - progress * 0.4))
    alpha_central = int(200 * (1 - progress * 0.5))
    draw.ellipse(
        [center[0] - central_glow_size, center[1] - central_glow_size,
         center[0] + central_glow_size, center[1] + central_glow_size],
        fill=(*color, alpha_central)
    )
