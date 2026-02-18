from datetime import datetime
from app import db

class Task(db.Model):
    """Task model representing a user's task with validation.
    
    Each task belongs to a single user and includes title, description,
    status tracking, priority level, and optional due date.
    """
    __tablename__ = 'tasks'
    
    # Define valid enum values for status and priority
    # Using constants makes it easy to maintain and reference elsewhere
    VALID_STATUSES = ['todo', 'in_progress', 'done']
    VALID_PRIORITIES = ['low', 'medium', 'high']
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='todo', nullable=False)
    priority = db.Column(db.String(10), default='medium')
    due_date = db.Column(db.DateTime)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def validate(self):
        """Validate task data before saving to database.
        
        This ensures data integrity at the model level, preventing
        invalid states from being persisted.
        
        Raises:
            ValueError: If any validation rule fails
        """
        # Title is required and can't be just whitespace
        if not self.title or len(self.title.strip()) == 0:
            raise ValueError("Title cannot be empty")
        
        # Status must be one of the predefined values
        if self.status not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(self.VALID_STATUSES)}")
        
        # Priority is optional, but if provided must be valid
        if self.priority and self.priority not in self.VALID_PRIORITIES:
            raise ValueError(f"Priority must be one of: {', '.join(self.VALID_PRIORITIES)}")
        
        # Don't allow setting due dates in the past
        if self.due_date and self.due_date < datetime.utcnow():
            raise ValueError("Due date cannot be in the past")

    def to_dict(self):
        """Convert task to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self):
        return f'<Task {self.title}>'
