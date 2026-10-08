"""
Helper script to calculate beat grid and audio timing markers for video synchronization.
Usage: python sync_beat_grid.py --bpm 105 --duration 57
"""

import argparse

def compute_grid(bpm: float, duration: float):
    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4
    total_bars = int(duration / bar_sec)
    
    print(f"=== Audio Sync Beat Grid ===")
    print(f"BPM: {bpm:.1f}")
    print(f"1 Beat: {beat_sec:.4f}s")
    print(f"1 Bar (4/4): {bar_sec:.4f}s")
    print(f"Total Bars in {duration:.1f}s: {total_bars}")
    print("\n--- Key Cut Milestones ---")
    
    milestones = [
        ("Bar 1.1 (Hook Start)", 0.0),
        ("Bar 1.3 (Hook Punch-in)", 2 * beat_sec),
        ("Bar 2.1 (Hook Climax)", bar_sec),
        ("Bar 3.1 (Brand Drop & Beat Impact)", 2 * bar_sec),
        ("Bar 4.1 (Feature 1 Start)", 3 * bar_sec),
        ("Bar 6.1 (Orbit / Docking)", 5 * bar_sec),
        ("Bar 8.1 (UI Showcase Tilt)", 7 * bar_sec),
        ("Bar 11.1 (Customization)", 10 * bar_sec),
        ("Bar 15.1 (Roadmap View)", 14 * bar_sec),
        ("Bar 19.1 (Updates & Social)", 18 * bar_sec),
        ("Bar 24.1 (CTA & Outro)", 23 * bar_sec),
    ]
    
    for label, t in milestones:
        if t <= duration:
            print(f"  [{t:6.2f}s] {label}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bpm", type=float, default=105.0)
    parser.add_argument("--duration", type=float, default=57.0)
    args = parser.parse_args()
    compute_grid(args.bpm, args.duration)
