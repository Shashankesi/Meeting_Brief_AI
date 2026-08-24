import sqlite3
import json
import sys

# Ensure UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("meeting_brief.db")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

m_id = 7
meeting = cursor.execute("SELECT * FROM meetings WHERE id=?", (m_id,)).fetchone()
print("=== MEETING ID 7 RECORD ===")
for k in meeting.keys():
    v = meeting[k]
    if k in ['transcript_raw', 'executive_summary', 'processing_telemetry']:
        print(f"\n--- {k} ---")
        print(v)
    else:
        print(f"{k}: {v}")

print("\n=== PARTICIPANTS ===")
for p in cursor.execute("SELECT * FROM participants WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(p))

print("\n=== TRANSCRIPT SEGMENTS (COUNT: {}) ===".format(cursor.execute("SELECT count(*) FROM transcript_segments WHERE meeting_id=?", (m_id,)).fetchone()[0]))
segs = cursor.execute("SELECT * FROM transcript_segments WHERE meeting_id=? ORDER BY segment_index ASC", (m_id,)).fetchall()
print(f"Total segments: {len(segs)}")
for s in segs[:5]:
    print("FIRST:", dict(s))
for s in segs[len(segs)//2:len(segs)//2+3]:
    print("MID:", dict(s))
for s in segs[-5:]:
    print("LAST:", dict(s))

print("\n=== TOPICS ===")
for t in cursor.execute("SELECT * FROM topics WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(t))

print("\n=== DECISIONS ===")
for d in cursor.execute("SELECT * FROM decisions WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(d))

print("\n=== ACTION ITEMS ===")
for a in cursor.execute("SELECT * FROM action_items WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(a))

print("\n=== RISKS ===")
for r in cursor.execute("SELECT * FROM risks WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(r))

print("\n=== QUESTIONS ===")
for q in cursor.execute("SELECT * FROM questions WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(q))

print("\n=== UNRESOLVED ISSUES ===")
for u in cursor.execute("SELECT * FROM unresolved_issues WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(u))

print("\n=== FOLLOW UP ITEMS ===")
for f in cursor.execute("SELECT * FROM follow_up_items WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(f))

print("\n=== MEETING CLAIMS ===")
for c in cursor.execute("SELECT * FROM meeting_claims WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(c))

print("\n=== EVIDENCE REFERENCES ===")
for e in cursor.execute("SELECT * FROM evidence_references WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(e))

print("\n=== EXPERIMENT RUNS ===")
for er in cursor.execute("SELECT * FROM experiment_runs WHERE meeting_id=?", (m_id,)).fetchall():
    print(dict(er))

conn.close()
