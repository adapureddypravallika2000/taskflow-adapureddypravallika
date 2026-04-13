from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models import Task, Project, User, TaskStatus, TaskPriority
import logging
import uuid as uuid_lib
from datetime import datetime

logger = logging.getLogger(__name__)
tasks_bp = Blueprint('tasks', __name__)

@tasks_bp.route('/<uuid:task_id>', methods=['PATCH'])
@jwt_required()
def update_task(task_id):
    """Update a task"""
    try:
        user_id = get_jwt_identity()
        user_uuid = uuid_lib.UUID(user_id)
        data = request.get_json()
        
        task = Task.query.get(task_id)
        
        if not task:
            return jsonify({'error': 'not found'}), 404
        
        # Check if user is project owner
        project = Project.query.get(task.project_id)
        if project.owner_id != user_uuid:
            return jsonify({'error': 'forbidden'}), 403
        
        errors = {}
        
        # Update fields
        if 'title' in data:
            if not data['title']:
                errors['title'] = 'cannot be empty'
            else:
                task.title = data['title']
        
        if 'description' in data:
            task.description = data['description']
        
        if 'status' in data:
            valid_statuses = ['todo', 'in_progress', 'done']
            if data['status'] not in valid_statuses:
                errors['status'] = f'must be one of: {", ".join(valid_statuses)}'
            else:
                task.status = TaskStatus(data['status'])
        
        if 'priority' in data:
            valid_priorities = ['low', 'medium', 'high']
            if data['priority'] not in valid_priorities:
                errors['priority'] = f'must be one of: {", ".join(valid_priorities)}'
            else:
                task.priority = TaskPriority(data['priority'])
        
        if 'assignee_id' in data:
            if data['assignee_id'] is None:
                task.assignee_id = None
            else:
                try:
                    assignee_uuid = uuid_lib.UUID(data['assignee_id'])
                    if not User.query.get(assignee_uuid):
                        errors['assignee_id'] = 'user not found'
                    else:
                        task.assignee_id = assignee_uuid
                except ValueError:
                    errors['assignee_id'] = 'invalid UUID'
        
        if 'due_date' in data:
            if data['due_date'] is None:
                task.due_date = None
            else:
                try:
                    task.due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00')).date()
                except ValueError:
                    errors['due_date'] = 'invalid date format'
        
        if errors:
            return jsonify({'error': 'validation failed', 'fields': errors}), 400
        
        task.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f"Task updated: {task_id}")
        
        return jsonify(task.to_dict()), 200
        
    except Exception as e:
        logger.error(f"Error updating task: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'internal server error'}), 500

@tasks_bp.route('/<uuid:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """Delete a task (project owner only)"""
    try:
        user_id = get_jwt_identity()
        user_uuid = uuid_lib.UUID(user_id)
        
        task = Task.query.get(task_id)
        
        if not task:
            return jsonify({'error': 'not found'}), 404
        
        # Check if user is project owner
        project = Project.query.get(task.project_id)
        if project.owner_id != user_uuid:
            return jsonify({'error': 'forbidden'}), 403
        
        db.session.delete(task)
        db.session.commit()
        
        logger.info(f"Task deleted: {task_id}")
        
        return '', 204
        
    except Exception as e:
        logger.error(f"Error deleting task: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'internal server error'}), 500
