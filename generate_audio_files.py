#!/usr/bin/env python3
"""
Script to generate missing audio files for the text_audio_complete_example.json
This script creates placeholder audio files with appropriate sounds using pydub.
"""

import os
from pydub import AudioSegment
from pydub.generators import Sine, Square, WhiteNoise, Triangle

def generate_silence(duration_ms=1000):
    """Generate silence."""
    return AudioSegment.silent(duration=duration_ms)

def generate_voice_over_placeholder(duration_ms=3000, filename="voiceover.mp3"):
    """Generate a placeholder voice-over sound (gentle tone with some variation)."""
    print(f"Generating voice-over: {filename}")
    
    # Create a gentle multi-tone sound to simulate speech
    base_freq = 200  # Hz - human speech range
    tone1 = Sine(base_freq).to_audio_segment(duration=duration_ms // 3)
    tone2 = Sine(base_freq * 1.2).to_audio_segment(duration=duration_ms // 3)
    tone3 = Sine(base_freq * 0.9).to_audio_segment(duration=duration_ms // 3)
    
    # Combine tones and add some variation
    voice_over = tone1 + tone2 + tone3
    
    # Reduce volume to make it more pleasant (-15 dB)
    voice_over = voice_over - 15
    
    # Add fade in and fade out
    voice_over = voice_over.fade_in(200).fade_out(300)
    
    return voice_over

def generate_pop_sound(duration_ms=300, filename="pop.wav"):
    """Generate a quick pop/click sound."""
    print(f"Generating pop sound: {filename}")
    
    # Create a quick chirp from high to low frequency
    freq_start = 800
    freq_end = 200
    
    # Generate a quick descending tone
    tone = Sine(freq_start).to_audio_segment(duration=duration_ms // 2)
    tone2 = Sine(freq_end).to_audio_segment(duration=duration_ms // 2)
    
    pop = tone + tone2
    pop = pop - 10  # Reduce volume
    
    # Very quick fade to make it sound like a pop
    pop = pop.fade_in(10).fade_out(50)
    
    return pop

def generate_typing_sound(duration_ms=500, filename="typing.wav"):
    """Generate a keyboard typing sound."""
    print(f"Generating typing sound: {filename}")
    
    # Create short clicks to simulate typing
    click_duration = 50
    num_clicks = duration_ms // 100
    
    typing_sound = AudioSegment.silent(duration=0)
    
    for i in range(num_clicks):
        # Random pitch variation for each click
        freq = 800 + (i % 3) * 100
        click = Square(freq).to_audio_segment(duration=click_duration)
        click = click - 20  # Reduce volume
        click = click.fade_in(5).fade_out(20)
        
        # Add the click with some silence
        typing_sound += click + AudioSegment.silent(duration=100 - click_duration)
    
    return typing_sound

def generate_pencil_sound(duration_ms=800, filename="pencil.wav"):
    """Generate a pencil drawing sound (subtle scratching)."""
    print(f"Generating pencil sound: {filename}")
    
    # Use white noise filtered and modulated to sound like pencil on paper
    noise = WhiteNoise().to_audio_segment(duration=duration_ms)
    
    # Reduce volume significantly and filter
    noise = noise - 25  # Much quieter
    
    # Add variation in volume to simulate drawing strokes
    noise = noise.fade_in(100).fade_out(200)
    
    return noise

def generate_whoosh_sound(duration_ms=500, filename="whoosh.wav"):
    """Generate a whoosh/swoosh sound."""
    print(f"Generating whoosh sound: {filename}")
    
    # Create a sweeping frequency effect
    noise = WhiteNoise().to_audio_segment(duration=duration_ms)
    
    # Reduce volume and add envelope
    noise = noise - 15
    noise = noise.fade_in(50).fade_out(200)
    
    return noise

def generate_ding_sound(duration_ms=800, filename="ding.wav"):
    """Generate a bell/ding sound."""
    print(f"Generating ding sound: {filename}")
    
    # Create a bell-like sound with harmonics
    fundamental = 800  # Hz
    tone1 = Sine(fundamental).to_audio_segment(duration=duration_ms)
    tone2 = Sine(fundamental * 2).to_audio_segment(duration=duration_ms) - 6
    tone3 = Sine(fundamental * 3).to_audio_segment(duration=duration_ms) - 12
    
    ding = tone1.overlay(tone2).overlay(tone3)
    
    # Bell-like envelope (quick attack, slow decay)
    ding = ding - 8
    ding = ding.fade_in(10).fade_out(500)
    
    return ding

def generate_impact_sound(duration_ms=400, filename="impact.wav"):
    """Generate an impact/hit sound."""
    print(f"Generating impact sound: {filename}")
    
    # Low frequency thump with quick decay
    thump = Sine(80).to_audio_segment(duration=duration_ms)
    
    # Add some noise for texture
    noise = WhiteNoise().to_audio_segment(duration=duration_ms // 2) - 20
    
    impact = thump.overlay(noise)
    impact = impact - 10
    impact = impact.fade_out(300)
    
    return impact

def generate_sparkle_sound(duration_ms=600, filename="sparkle.wav"):
    """Generate a magical sparkle sound."""
    print(f"Generating sparkle sound: {filename}")
    
    # High frequency chimes with ascending pitch
    freqs = [1200, 1500, 1800, 2200]
    sparkle = AudioSegment.silent(duration=0)
    
    segment_duration = duration_ms // len(freqs)
    
    for freq in freqs:
        tone = Triangle(freq).to_audio_segment(duration=segment_duration)
        tone = tone - 12
        tone = tone.fade_in(20).fade_out(100)
        sparkle += tone
    
    return sparkle

def generate_celebration_sound(duration_ms=1500, filename="celebration.wav"):
    """Generate a celebration sound (happy jingle)."""
    print(f"Generating celebration sound: {filename}")
    
    # Create a simple happy melody
    notes = [
        (523, 200),  # C5
        (659, 200),  # E5
        (784, 200),  # G5
        (1047, 300), # C6
    ]
    
    celebration = AudioSegment.silent(duration=0)
    
    for freq, duration in notes:
        tone = Sine(freq).to_audio_segment(duration=duration)
        tone = tone - 10
        tone = tone.fade_in(20).fade_out(50)
        celebration += tone + AudioSegment.silent(duration=50)
    
    # Pad to requested duration
    if len(celebration) < duration_ms:
        celebration += AudioSegment.silent(duration=duration_ms - len(celebration))
    
    return celebration

def generate_background_music(duration_ms=10000, filename="background.mp3"):
    """Generate simple background music (gentle melody loop)."""
    print(f"Generating background music: {filename}")
    
    # Create a simple, pleasant melody loop
    # Using a pentatonic scale for a pleasant sound
    notes = [
        (262, 800),  # C4
        (294, 400),  # D4
        (330, 400),  # E4
        (392, 800),  # G4
        (440, 400),  # A4
        (392, 400),  # G4
        (330, 800),  # E4
        (262, 800),  # C4
    ]
    
    # Create the melody
    melody = AudioSegment.silent(duration=0)
    for freq, duration in notes:
        tone = Sine(freq).to_audio_segment(duration=duration)
        # Add second harmonic for richness
        harmonic = Sine(freq * 2).to_audio_segment(duration=duration) - 10
        combined = tone.overlay(harmonic)
        combined = combined - 18  # Quiet background music
        combined = combined.fade_in(50).fade_out(50)
        melody += combined
    
    # Loop the melody to fill duration
    full_music = AudioSegment.silent(duration=0)
    while len(full_music) < duration_ms:
        full_music += melody
    
    # Trim to exact duration
    full_music = full_music[:duration_ms]
    
    # Overall fade in and out
    full_music = full_music.fade_in(1000).fade_out(1000)
    
    return full_music

def main():
    """Generate all missing audio files."""
    print("="*60)
    print("Generating Audio Files for text_audio_complete_example.json")
    print("="*60)
    
    # Ensure audio directory exists
    audio_dir = "audio"
    os.makedirs(audio_dir, exist_ok=True)
    
    # Generate voice-over files (MP3)
    files_to_generate = []
    
    # Voice-overs (3-5 seconds each)
    files_to_generate.extend([
        ("slide1_voiceover.mp3", generate_voice_over_placeholder(3000, "slide1_voiceover.mp3")),
        ("slide2_narration.mp3", generate_voice_over_placeholder(4000, "slide2_narration.mp3")),
        ("slide4_explanation.mp3", generate_voice_over_placeholder(5000, "slide4_explanation.mp3")),
        ("final_message.mp3", generate_voice_over_placeholder(3500, "final_message.mp3")),
    ])
    
    # Sound effects (WAV files)
    files_to_generate.extend([
        ("text_pop.wav", generate_pop_sound(300, "text_pop.wav")),
        ("typing_start.wav", generate_typing_sound(500, "typing_start.wav")),
        ("typing_end.wav", generate_typing_sound(400, "typing_end.wav")),
        ("pencil_start.wav", generate_pencil_sound(600, "pencil_start.wav")),
        ("pencil_finish.wav", generate_pencil_sound(800, "pencil_finish.wav")),
        ("swoosh.wav", generate_whoosh_sound(500, "swoosh.wav")),
        ("title_whoosh.wav", generate_whoosh_sound(600, "title_whoosh.wav")),
        ("subtitle_appear.wav", generate_pop_sound(400, "subtitle_appear.wav")),
        ("bullet_1.wav", generate_pop_sound(200, "bullet_1.wav")),
        ("bullet_2.wav", generate_pop_sound(200, "bullet_2.wav")),
        ("bullet_3.wav", generate_pop_sound(200, "bullet_3.wav")),
        ("magic_sparkle.wav", generate_sparkle_sound(600, "magic_sparkle.wav")),
        ("impact_1.wav", generate_impact_sound(400, "impact_1.wav")),
        ("impact_2.wav", generate_impact_sound(400, "impact_2.wav")),
        ("final_ding.wav", generate_ding_sound(800, "final_ding.wav")),
        ("celebration.wav", generate_celebration_sound(1500, "celebration.wav")),
    ])
    
    # Background music
    files_to_generate.append(
        ("soft_background.mp3", generate_background_music(10000, "soft_background.mp3"))
    )
    
    # Export all files
    print("\n" + "="*60)
    print("Exporting audio files...")
    print("="*60)
    
    for filename, audio in files_to_generate:
        filepath = os.path.join(audio_dir, filename)
        
        # Determine format from extension
        if filename.endswith('.mp3'):
            audio.export(filepath, format="mp3", bitrate="128k")
        else:
            audio.export(filepath, format="wav")
        
        file_size = os.path.getsize(filepath)
        print(f"✅ Created: {filepath} ({file_size / 1024:.1f} KB)")
    
    print("\n" + "="*60)
    print("✅ All audio files generated successfully!")
    print("="*60)
    print(f"\nTotal files created: {len(files_to_generate)}")
    print(f"Location: {os.path.abspath(audio_dir)}/")
    print("\nYou can now run the text_audio_complete_example.json without warnings.")

if __name__ == "__main__":
    main()
