"""Durable single-consumer queue. Times are Unix seconds, not timer ticks."""
class Queue:
    def __init__(self, db):
        self.db = db
        db.executescript('''
            CREATE TABLE IF NOT EXISTS plans (
                id INTEGER PRIMARY KEY, project INTEGER NOT NULL REFERENCES projects(id),
                due INTEGER NOT NULL, period INTEGER NOT NULL, state TEXT NOT NULL,
                missed INTEGER DEFAULT 0, result TEXT DEFAULT '');
            CREATE UNIQUE INDEX IF NOT EXISTS one_active ON plans(state) WHERE state='running';
            CREATE TABLE IF NOT EXISTS skipped(plan INTEGER, first_due INTEGER, count INTEGER);
        ''')

    def add(self, key, due, period=0):
        if period < 0 or not self.db.execute('SELECT 1 FROM projects WHERE id=?', (key,)).fetchone():
            raise ValueError('invalid plan')
        with self.db:
            return self.db.execute("INSERT INTO plans(project,due,period,state) VALUES(?,?,?,'scheduled')",
                                   (key, int(due), int(period))).lastrowid

    def rows(self):
        return self.db.execute('SELECT * FROM plans ORDER BY id DESC').fetchall()

    def change(self, plan, state):
        allowed = {'disabled': ('scheduled','queued'), 'scheduled': ('disabled',),
                   'cancelled': ('disabled','queued','scheduled','running')}
        with self.db:
            old, = self.db.execute('SELECT state FROM plans WHERE id=?', (plan,)).fetchone()
            if old in allowed[state]:
                self.db.execute('UPDATE plans SET state=? WHERE id=?', (state, plan))
                return True
        return False

    def recover(self):
        # Called only by the owner of the GUI instance lock.
        for plan, _, _, _, state, *_ in self.rows():
            if state == 'running':
                self.finish(plan, 'interrupted')

    def finish(self, plan, result):
        with self.db:
            self.db.execute('''UPDATE plans SET result=?,
                state=CASE WHEN period>0 THEN 'scheduled' ELSE 'finished' END
                WHERE id=? AND state='running' ''', (result, plan))

    def poll(self, now, idle):
        now = int(now)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            pending = self.db.execute("SELECT id,due,period FROM plans WHERE state='scheduled' AND due<=?",
                                      (now,)).fetchall()
            for plan, due, period in pending:
                # Allow 5s timer jitter. Never replay a burst after downtime.
                count = 0 if now-due <= 5 else ((now-due-6)//period+1 if period else 1)
                if count:
                    self.db.execute('INSERT INTO skipped VALUES(?,?,?)', (plan, due, count))
                    due += period*count
                state = 'missed' if count and not period else 'queued' if due <= now else 'scheduled'
                self.db.execute('UPDATE plans SET state=?,due=?,missed=missed+? WHERE id=?',
                                (state, due, count, plan))
            if not idle or self.db.execute("SELECT 1 FROM plans WHERE state='running'").fetchone():
                return None
            job = self.db.execute("SELECT id,project FROM plans WHERE state='queued' ORDER BY due,id LIMIT 1").fetchone()
            if job:
                self.db.execute("UPDATE plans SET state='running',due=due+period WHERE id=?", (job[0],))
            return job
