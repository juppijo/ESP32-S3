import mido

mid = mido.MidiFile("Bohemian_Rhapsody.mid")
out = mido.MidiFile(ticks_per_beat=mid.ticks_per_beat)

# Beispiel: Spur 5 (1-basiert) -> Index 4
target_index = 1
if target_index < len(mid.tracks):
    out.tracks.append(mid.tracks[target_index])
    out.save("Bohemian_Rhapsody_Piano_Track5.mid")
    print("Gespeichert.")
else:
    print(f"Datei hat nur {len(mid.tracks)} Spuren.")
