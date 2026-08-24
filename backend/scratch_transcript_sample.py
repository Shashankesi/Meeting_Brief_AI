import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("meeting_brief.db")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

m_id = 7
segs = cursor.execute("SELECT * FROM transcript_segments WHERE meeting_id=? ORDER BY segment_index ASC", (m_id,)).fetchall()

print(f"Total segments: {len(segs)}")
print("\n--- SAMPLE: FIRST 20 SEGMENTS (0:00 to ~1:30) ---")
for s in segs[:20]:
    print(f"[{s['timestamp_start']} - {s['timestamp_end']}] #{s['segment_index']} ({s['speaker_name']}): {s['clean_text']}")

print("\n--- SAMPLE: MIDDLE 20 SEGMENTS (~4:30 to ~6:00) ---")
mid = len(segs) // 2
for s in segs[mid-10:mid+10]:
    print(f"[{s['timestamp_start']} - {s['timestamp_end']}] #{s['segment_index']} ({s['speaker_name']}): {s['clean_text']}")

print("\n--- SAMPLE: LAST 20 SEGMENTS (~9:00 to ~10:33) ---")
for s in segs[-20:]:
    print(f"[{s['timestamp_start']} - {s['timestamp_end']}] #{s['segment_index']} ({s['speaker_name']}): {s['clean_text']}")
