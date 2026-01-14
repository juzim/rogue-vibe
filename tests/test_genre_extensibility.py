#!/usr/bin/env python3
"""
Test: Genre Extensibility System

This test verifies that adding a new section/genre does NOT require
modifying game.py code. The architecture should be fully extensible
through the registry pattern.
"""

import pytest
from game_architecture import SectionRegistry


def test_all_genres_have_handlers():
    """Test that every registered section has corresponding handlers
    
    This ensures that adding a new section to SectionRegistry automatically
    makes it playable without modifying game.py's if/elif chains.
    """
    sections = SectionRegistry.get_all_sections()
    
    # Get list of all genres from registered sections
    genres = [section.genre for section in sections]
    
    # Import the genre handler registry (will create this in refactoring)
    from game_architecture import GenreHandlerRegistry
    
    # Verify every genre has handlers registered
    for genre in genres:
        handler = GenreHandlerRegistry.get_handler(genre)
        
        # Each handler should have these required methods
        assert handler is not None, f"No handler registered for genre: {genre}"
        assert hasattr(handler, "should_enter"), f"Handler for {genre} missing 'should_enter' method"
        assert hasattr(handler, "enter_mode"), f"Handler for {genre} missing 'enter_mode' method"
        
        # Verify handler is callable
        assert callable(handler.should_enter), f"{genre} handler.should_enter is not callable"
        assert callable(handler.enter_mode), f"{genre} handler.enter_mode is not callable"


def test_genre_dispatch_is_automatic():
    """Test that genre dispatch works automatically for all registered genres
    
    This test simulates wave progression and verifies that the system
    automatically handles any genre without hardcoded if/elif chains.
    """
    from space_invaders import get_next_wave_content
    from game_architecture import GenreHandlerRegistry
    
    # Get all waves up to completion
    total_waves = 12  # 4 sections × 3 waves
    
    for wave_num in range(1, total_waves + 1):
        content = get_next_wave_content(wave_num)
        
        if content["type"] == "complete":
            continue
        
        genre = content["mode"]
        
        # The handler registry should have a handler for this genre
        handler = GenreHandlerRegistry.get_handler(genre)
        assert handler is not None, f"Wave {wave_num}: No handler for genre '{genre}'"
        
        # Verify the handler knows whether to enter this mode
        # (Mock game state for testing)
        mock_game_state = {"content": content, "wave": wave_num}
        should_enter = handler.should_enter(mock_game_state)
        
        # For matching content, should_enter should return True
        assert should_enter == True, f"Wave {wave_num}: Handler for {genre} should enter but returned False"


def test_adding_new_section_requires_no_game_changes():
    """Test that the current architecture allows adding sections without game.py changes
    
    This is a documentation test that verifies the architecture principle:
    Adding a new section should only require:
    1. Adding domain logic module (domain/new_game.py)
    2. Adding section to SectionRegistry
    3. Registering handler in GenreHandlerRegistry
    
    NO changes to game.py's wave progression logic should be needed.
    """
    sections = SectionRegistry.get_all_sections()
    
    # Should have 4 sections currently
    assert len(sections) == 4, "Expected 4 sections (invaders, sidescroll, jrpg, match3)"
    
    # Verify each section's genre
    expected_genres = ["invaders", "sidescroll", "jrpg", "match3"]
    actual_genres = [s.genre for s in sections]
    
    assert actual_genres == expected_genres, f"Expected {expected_genres}, got {actual_genres}"
    
    # The architecture should support adding a 5th section by:
    # 1. Adding to SectionRegistry.get_all_sections()
    # 2. Registering a handler in GenreHandlerRegistry
    # That's it! No game.py changes needed.
    
    # This test passes if the GenreHandlerRegistry exists and works
    from game_architecture import GenreHandlerRegistry
    
    # Verify all current genres have handlers
    for genre in expected_genres:
        handler = GenreHandlerRegistry.get_handler(genre)
        assert handler is not None, f"Missing handler for {genre}"


def test_wave_content_matches_section_progression():
    """Test that wave content correctly maps to section progression
    
    Verifies the dynamic wave system returns correct content for:
    - Waves 1-3: invaders (boss at 3)
    - Waves 4-6: sidescroll (boss at 6)
    - Waves 7-9: jrpg (boss at 9)
    - Waves 10-12: match3 (boss at 12)
    - Wave 13+: complete
    """
    from space_invaders import get_next_wave_content
    
    expected_progression = [
        # Invaders section
        (1, "invaders", False),
        (2, "invaders", False),
        (3, "invaders", True),  # boss
        # Sidescroll section
        (4, "sidescroll", False),
        (5, "sidescroll", False),
        (6, "sidescroll", True),  # boss
        # JRPG section
        (7, "jrpg", False),
        (8, "jrpg", False),
        (9, "jrpg", True),  # boss
        # Match-3 section (NEW!)
        (10, "match3", False),
        (11, "match3", False),
        (12, "match3", True),  # boss
        # Complete
        (13, "complete", False),
    ]
    
    for wave, expected_genre, is_boss in expected_progression:
        content = get_next_wave_content(wave)
        
        if expected_genre == "complete":
            assert content["type"] == "complete", f"Wave {wave} should be complete"
        else:
            assert content["mode"] == expected_genre, f"Wave {wave} should be {expected_genre}, got {content['mode']}"
            
            if is_boss:
                assert content["type"] == "boss", f"Wave {wave} should be boss"
            else:
                assert content["type"] == expected_genre, f"Wave {wave} should be regular {expected_genre}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
