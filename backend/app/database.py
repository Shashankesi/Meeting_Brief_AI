from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from .config import settings

# For SQLite, enable check_same_thread=False
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def migrate_schema():
    """Ensures existing SQLite tables have newly added columns without crashing."""
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            # Check meetings table
            res = conn.execute(text("PRAGMA table_info(meetings)"))
            existing_cols = {row[1] for row in res.fetchall()}
            
            if "structured_summary" not in existing_cols:
                conn.execute(text("ALTER TABLE meetings ADD COLUMN structured_summary JSON DEFAULT '{}'"))
            if "summary_grounding_status" not in existing_cols:
                conn.execute(text("ALTER TABLE meetings ADD COLUMN summary_grounding_status VARCHAR DEFAULT 'GROUNDED'"))
            if "validation_telemetry" not in existing_cols:
                conn.execute(text("ALTER TABLE meetings ADD COLUMN validation_telemetry JSON DEFAULT '{}'"))
                
            # Check decisions table
            res_dec = conn.execute(text("PRAGMA table_info(decisions)"))
            dec_cols = {row[1] for row in res_dec.fetchall()}
            if "validation_status" not in dec_cols:
                conn.execute(text("ALTER TABLE decisions ADD COLUMN validation_status VARCHAR DEFAULT 'VERIFIED_DECISION'"))
            if "validation_score" not in dec_cols:
                conn.execute(text("ALTER TABLE decisions ADD COLUMN validation_score FLOAT DEFAULT 1.0"))
            if "validation_reason" not in dec_cols:
                conn.execute(text("ALTER TABLE decisions ADD COLUMN validation_reason TEXT"))
            if "context_segment_ids" not in dec_cols:
                conn.execute(text("ALTER TABLE decisions ADD COLUMN context_segment_ids JSON DEFAULT '[]'"))

            # Check action_items table
            res_act = conn.execute(text("PRAGMA table_info(action_items)"))
            act_cols = {row[1] for row in res_act.fetchall()}
            if "validation_status" not in act_cols:
                conn.execute(text("ALTER TABLE action_items ADD COLUMN validation_status VARCHAR DEFAULT 'VERIFIED_ACTION'"))
            if "validation_score" not in act_cols:
                conn.execute(text("ALTER TABLE action_items ADD COLUMN validation_score FLOAT DEFAULT 1.0"))
            if "validation_reason" not in act_cols:
                conn.execute(text("ALTER TABLE action_items ADD COLUMN validation_reason TEXT"))
            if "context_segment_ids" not in act_cols:
                conn.execute(text("ALTER TABLE action_items ADD COLUMN context_segment_ids JSON DEFAULT '[]'"))
                
            conn.commit()
    except Exception as e:
        # If tables don't exist yet, Base.metadata.create_all will create them with all columns
        pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

