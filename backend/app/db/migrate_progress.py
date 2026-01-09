"""
Database migration for progress tracking tables
Requirements: 8.1, 8.2, 8.4, 8.5
"""

import sqlite3
import os
from pathlib import Path

def run_migration():
    """Run the progress tracking migration"""
    
    # Get database path
    db_path = Path(__file__).parent.parent.parent / "lms.db"
    
    # Connect to database
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    try:
        # Create completion_rules table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS completion_rules (
                id TEXT PRIMARY KEY,
                module_id TEXT NOT NULL,
                rule_type TEXT NOT NULL,
                rule_config TEXT NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (module_id) REFERENCES learning_modules (id)
            )
        """)
        
        # Create module_progress table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS module_progress (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                module_id TEXT NOT NULL,
                completion_percentage REAL DEFAULT 0.0,
                pages_completed INTEGER DEFAULT 0,
                total_pages INTEGER DEFAULT 0,
                time_spent_seconds INTEGER DEFAULT 0,
                assessment_score REAL,
                assessment_passed BOOLEAN,
                status TEXT DEFAULT 'not_started',
                last_accessed_at TIMESTAMP,
                completed_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (module_id) REFERENCES learning_modules (id),
                UNIQUE(user_id, module_id)
            )
        """)
        
        # Create completion_events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS completion_events (
                id TEXT PRIMARY KEY,
                progress_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                event_data TEXT,
                triggered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (progress_id) REFERENCES module_progress (id)
            )
        """)
        
        # Create completion_notifications table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS completion_notifications (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                module_id TEXT NOT NULL,
                notification_type TEXT NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                is_read BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (module_id) REFERENCES learning_modules (id)
            )
        """)
        
        # Create indexes for better performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_completion_rules_module ON completion_rules(module_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_module_progress_user ON module_progress(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_module_progress_module ON module_progress(module_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_module_progress_status ON module_progress(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_completion_events_progress ON completion_events(progress_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_completion_notifications_user ON completion_notifications(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_completion_notifications_unread ON completion_notifications(user_id, is_read)")
        
        # Commit changes
        conn.commit()
        print("✅ Progress tracking tables created successfully")
        
        # Populate initial progress data for existing users
        populate_initial_progress(cursor)
        conn.commit()
        print("✅ Initial progress data populated")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Migration failed: {e}")
        raise
    finally:
        conn.close()

def populate_initial_progress(cursor):
    """Populate initial progress data for existing users and modules"""
    
    # Get all published modules
    cursor.execute("""
        SELECT lm.id, lm.team_id, COUNT(mp.id) as page_count
        FROM learning_modules lm
        LEFT JOIN module_pages mp ON lm.id = mp.module_id
        WHERE lm.status = 'published'
        GROUP BY lm.id, lm.team_id
    """)
    modules = cursor.fetchall()
    
    # Get all users who are learners in teams with published modules
    for module_id, team_id, page_count in modules:
        cursor.execute("""
            SELECT DISTINCT tm.user_id
            FROM team_memberships tm
            WHERE tm.team_id = ? AND tm.role IN ('learner', 'content_author', 'team_admin', 'platform_admin')
        """, (team_id,))
        users = cursor.fetchall()
        
        for (user_id,) in users:
            # Check if progress record already exists
            cursor.execute("""
                SELECT id FROM module_progress 
                WHERE user_id = ? AND module_id = ?
            """, (user_id, module_id))
            
            if not cursor.fetchone():
                # Create initial progress record
                import uuid
                progress_id = str(uuid.uuid4())
                
                # Calculate existing progress from learning sessions
                cursor.execute("""
                    SELECT 
                        COUNT(DISTINCT pte.page_version_id) as pages_viewed,
                        COALESCE(SUM(ls.total_time_seconds), 0) as total_time
                    FROM learning_sessions ls
                    LEFT JOIN page_time_events pte ON ls.id = pte.learning_session_id
                    LEFT JOIN module_versions mv ON ls.module_version_id = mv.id
                    WHERE ls.user_id = ? AND mv.module_id = ?
                """, (user_id, module_id))
                
                result = cursor.fetchone()
                pages_viewed = result[0] if result[0] else 0
                total_time = result[1] if result[1] else 0
                
                # Calculate completion percentage
                completion_percentage = (pages_viewed / page_count * 100) if page_count > 0 else 0
                
                # Determine status
                if pages_viewed == 0:
                    status = 'not_started'
                elif pages_viewed >= page_count:
                    status = 'completed'
                else:
                    status = 'in_progress'
                
                # Get last accessed time
                cursor.execute("""
                    SELECT MAX(pte.exit_at)
                    FROM page_time_events pte
                    JOIN learning_sessions ls ON pte.learning_session_id = ls.id
                    JOIN module_versions mv ON ls.module_version_id = mv.id
                    WHERE ls.user_id = ? AND mv.module_id = ?
                """, (user_id, module_id))
                
                last_accessed = cursor.fetchone()[0]
                
                # Insert progress record
                cursor.execute("""
                    INSERT INTO module_progress (
                        id, user_id, module_id, completion_percentage, 
                        pages_completed, total_pages, time_spent_seconds,
                        status, last_accessed_at, completed_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    progress_id, user_id, module_id, completion_percentage,
                    pages_viewed, page_count, total_time,
                    status, last_accessed, 
                    last_accessed if status == 'completed' else None
                ))

if __name__ == "__main__":
    run_migration()