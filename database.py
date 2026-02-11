import sqlite3
import datetime
import os

class AttendanceDatabase:
    def __init__(self, db_path='data/attendance.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                email TEXT,
                department TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT NOT NULL,
                check_in TIMESTAMP,
                check_out TIMESTAMP,
                date DATE,
                status TEXT DEFAULT 'present',
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Create settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, name, email=None, department=None):
        """Add a new user to the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (name, email, department)
                VALUES (?, ?, ?)
            ''', (name, email, department))
            conn.commit()
            user_id = cursor.lastrowid
            return user_id
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()
    
    def get_user_by_name(self, name):
        """Get user information by name"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE name = ?', (name,))
        user = cursor.fetchone()
        conn.close()
        
        return user
    
    def get_all_users(self):
        """Get all users"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users ORDER BY name')
        users = cursor.fetchall()
        conn.close()
        
        return users
    
    def mark_attendance(self, name, check_in=None, check_out=None):
        """Mark attendance for a user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.date.today()
        
        # Check if user exists
        user = self.get_user_by_name(name)
        if not user:
            # Auto-create user if not exists
            user_id = self.add_user(name)
            if not user_id:
                return False
        else:
            user_id = user[0]
        
        # Check if already marked today
        cursor.execute('''
            SELECT * FROM attendance 
            WHERE user_id = ? AND date = ?
        ''', (user_id, today))
        
        existing = cursor.fetchone()
        
        if existing:
            # Update existing record
            if check_in and not existing[3]:  # Update check_in if empty
                cursor.execute('''
                    UPDATE attendance SET check_in = ? WHERE id = ?
                ''', (check_in, existing[0]))
            elif check_out and not existing[4]:  # Update check_out if empty
                cursor.execute('''
                    UPDATE attendance SET check_out = ? WHERE id = ?
                ''', (check_out, existing[0]))
        else:
            # Create new record
            cursor.execute('''
                INSERT INTO attendance (user_id, name, check_in, check_out, date)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, name, check_in, check_out, today))
        
        conn.commit()
        conn.close()
        return True
    
    def get_attendance_today(self):
        """Get today's attendance records"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.date.today()
        cursor.execute('''
            SELECT u.name, u.email, u.department, a.check_in, a.check_out, a.status
            FROM attendance a
            JOIN users u ON a.user_id = u.id
            WHERE a.date = ?
            ORDER BY a.check_in
        ''', (today,))
        
        records = cursor.fetchall()
        conn.close()
        
        return records
    
    def get_attendance_by_date_range(self, start_date, end_date):
        """Get attendance records for a date range"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.name, u.email, u.department, a.check_in, a.check_out, a.date, a.status
            FROM attendance a
            JOIN users u ON a.user_id = u.id
            WHERE a.date BETWEEN ? AND ?
            ORDER BY a.date, a.check_in
        ''', (start_date, end_date))
        
        records = cursor.fetchall()
        conn.close()
        
        return records
    
    def get_attendance_stats(self, start_date=None, end_date=None):
        """Get attendance statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if not start_date:
            start_date = datetime.date.today() - datetime.timedelta(days=30)
        if not end_date:
            end_date = datetime.date.today()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total_days,
                COUNT(DISTINCT user_id) as unique_users,
                COUNT(CASE WHEN status = 'present' THEN 1 END) as present_days,
                COUNT(CASE WHEN status = 'absent' THEN 1 END) as absent_days
            FROM attendance
            WHERE date BETWEEN ? AND ?
        ''', (start_date, end_date))
        
        stats = cursor.fetchone()
        conn.close()
        
        return {
            'total_days': stats[0],
            'unique_users': stats[1],
            'present_days': stats[2],
            'absent_days': stats[3]
        }
    
    def delete_user(self, user_id):
        """Delete a user and their attendance records"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM attendance WHERE user_id = ?', (user_id,))
        cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
        
        conn.commit()
        conn.close()
    
    def update_user(self, user_id, name=None, email=None, department=None):
        """Update user information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if name:
            updates.append('name = ?')
            params.append(name)
        if email:
            updates.append('email = ?')
            params.append(email)
        if department:
            updates.append('department = ?')
            params.append(department)
        
        if updates:
            params.append(user_id)
            cursor.execute(f'''
                UPDATE users SET {', '.join(updates)} WHERE id = ?
            ''', params)
            conn.commit()
        
        conn.close()
