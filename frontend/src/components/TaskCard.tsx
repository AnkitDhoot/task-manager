import React from 'react';
import { Edit2, Trash2, Calendar, AlertCircle } from 'lucide-react';
import { tasksAPI } from '../services/api';
import './TaskCard.css';

/**
 * TaskCard component displays a single task with actions.
 * 
 * Handles status updates, editing, and deletion. Color-codes
 * status and priority for quick visual scanning.
 */
function TaskCard({ task, onEdit, onDelete, onRefresh }) {
  // Map status to color for visual distinction
  const getStatusColor = (status) => {
    switch (status) {
      case 'todo':
        return '#f59e0b';
      case 'in_progress':
        return '#3b82f6';
      case 'done':
        return '#10b981';
      default:
        return '#718096';
    }
  };

  // Map priority to color (high=red, medium=orange, low=green)
  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high':
        return '#ef4444';
      case 'medium':
        return '#f59e0b';
      case 'low':
        return '#10b981';
      default:
        return '#718096';
    }
  };

  // Quick status update without opening edit modal
  const handleStatusChange = async (newStatus) => {
    try {
      await tasksAPI.updateTask(task.id, { ...task, status: newStatus });
      onRefresh();
    } catch (error) {
      console.error('Error updating task status:', error);
    }
  };

  // Format ISO date string to readable format
  const formatDate = (dateString) => {
    if (!dateString) return null;
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  return (
    <div className="task-card">
      <div className="task-card-header">
        <div className="task-title-section">
          <h3 className="task-title">{task.title}</h3>
          <div className="task-badges">
            <span 
              className="status-badge" 
              style={{ backgroundColor: getStatusColor(task.status) }}
            >
              {task.status.replace('_', ' ')}
            </span>
            {task.priority && (
              <span 
                className="priority-badge"
                style={{ borderColor: getPriorityColor(task.priority), color: getPriorityColor(task.priority) }}
              >
                <AlertCircle size={12} />
                {task.priority}
              </span>
            )}
          </div>
        </div>
        <div className="task-actions">
          <button className="icon-btn edit-btn" onClick={() => onEdit(task)}>
            <Edit2 size={16} />
          </button>
          <button className="icon-btn delete-btn" onClick={() => onDelete(task.id)}>
            <Trash2 size={16} />
          </button>
        </div>
      </div>

      {task.description && (
        <p className="task-description">{task.description}</p>
      )}

      <div className="task-footer">
        <div className="task-meta">
          {task.due_date && (
            <div className="task-due-date">
              <Calendar size={14} />
              <span>{formatDate(task.due_date)}</span>
            </div>
          )}
        </div>
        <div className="status-selector">
          <select
            value={task.status}
            onChange={(e) => handleStatusChange(e.target.value)}
            className="status-select"
            style={{ borderColor: getStatusColor(task.status) }}
          >
            <option value="todo">To Do</option>
            <option value="in_progress">In Progress</option>
            <option value="done">Done</option>
          </select>
        </div>
      </div>
    </div>
  );
}

export default TaskCard;
