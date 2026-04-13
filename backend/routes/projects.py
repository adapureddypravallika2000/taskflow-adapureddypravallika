from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models import Project, Task, User
import logging
import uuid as uuid_lib

logger = logging.getLogger(__name__)
projects_bp = Blueprint('projects', __name__)

@projects_bp.route('', methods=['GET'])
@jwt_required()
def get_projects():
    """List projects the current user owns or has tasks in"""
    try:
        user_id = get_jwt_identity()
        user_uuid = uuid_lib.UUID(user_id)
        
        # Get projects owned by user or where user has tasks
        owned_projects = Project.query.filter_by(owner_id=user_uuid).all()
        
        # Get projects where user has assigned tasks
        task_projects = db.session.query(Project).join(Task).filter(
            Task.assignee_id == user_uuid
        ).distinct().all()
        
        # Combine and deduplicate
        all_projects = {str(p.id): p for p in owned_projects + task_projects}
        
        return jsonify({
            'projects': [p.to_dict() for p in all_projects.values()]
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching projects: {str(e)}")
        return jsonify({'error': 'internal server error'}), 500

@projects_bp.route('', methods=['POST'])
@jwt_required()
def create_project():
    """Create a new project"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validation
        errors = {}
        if not data.get('name'):
            errors['name'] = 'is required'
        
        if errors:
            return jsonify({'error': 'validation failed', 'fields': errors}), 400
        
        # Create project
        project = Project(
            name=data['name'],
            description=data.get('description'),
            owner_id=uuid_lib.UUID(user_id)
        )
        
        db.session.add(project)
        db.session.commit()
        
        logger.info(f"Project created: {project.name} by user {user_id}")
        
        return jsonify(project.to_dict()), 201
        
    except Exception as e:
        logger.error(f"Error creating project: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'internal server error'}), 500

@projects_bp.route('/<uuid:project_id>', methods=['GET'])
@jwt_required()
def get_project(project_id):
    """Get project details with its tasks"""
    try:
        user_id = get_jwt_identity()
        user_uuid = uuid_lib.UUID(user_id)
        
        project = Project.query.get(project_id)
        
        if not project:
            return jsonify({'error': 'not found'}), 404
        
        # Check if user has access (owner or has tasks in project)
        has_access = (
            project.owner_id == user_uuid or
            Task.query.filter_by(project_id=project_id, assignee_id=user_uuid).first() is not None
        )
        
        if not has_access:
            return jsonify({'error': 'forbidden'}), 403
        
        return jsonify(project.to_dict(include_tasks=True)), 200
        
    except Exception as e:
        logger.error(f"Error fetching project: {str(e)}")
        return jsonify({'error': 'internal server error'}), 500

@projects_bp.route('/<uuid:project_id>', methods=['PATCH'])
@jwt_required()
def update_project(project_id):
    """Update project (owner only)"""
    try:
        user_id = get_jwt_identity()
        user_uuid = uuid_lib.UUID(user_id)
        data = request.get_json()
        
        project = Project.query.get(project_id)
        
        if not project:
            return jsonify({'error': 'not found'}), 404
        
        # Check ownership
        if project.owner_id != user_uuid:
            return jsonify({'error': 'forbidden'}), 403
        
        # Update fields
        if 'name' in data:
            if not data['name']:
                return jsonify({'error': 'validation failed', 'fields': {'name': 'cannot be empty'}}), 400
            project.name = data['name']
        
        if 'description' in data:
            project.description = data['description']
        
        db.session.commit()
        
        logger.info(f"Project updated: {project.id}")
        
        return jsonify(project.to_dict()), 200
        
    except Exception as e:
        logger.error(f"Error updating project: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'internal server error'}), 500

@projects_bp.route('/<uuid:project_id>', methods=['DELETE'])
@jwt_required()
def delete_project(project_id):
    """Delete project and all its tasks (owner only)"""
    try:
        user_id = get_jwt_identity()
        user_uuid = uuid_lib.UUID(user_id)
        
        project = Project.query.get(project_id)
        
        if not project:
            return jsonify({'error': 'not found'}), 404
        
        # Check ownership
        if project.owner_id != user_uuid:
            return jsonify({'error': 'forbidden'}), 403
        
        db.session.delete(project)
        db.session.commit()
        
        logger.info(f"Project deleted: {project_id}")
        
        return '', 204
        
    except Exception as e:
        logger.error(f"Error deleting project: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'internal server error'}), 500

@projects_bp.route('/<uuid:project_id>/tasks', methods=['GET'])
@jwt_required()
def get_project_tasks(project_id):
    """List tasks for a project with optional filters"""
    try:
        user_id = get_jwt_identity()
        user_uuid = uuid_lib.UUID(user_id)
        
        project = Project.query.get(project_id)
        
        if not project:
            return jsonify({'error': 'not found'}), 404
        
        # Check access
        has_access = (
            project.owner_id == user_uuid or
            Task.query.filter_by(project_id=project_id, assignee_id=user_uuid).first() is not None
        )
        
        if not has_access:
            return jsonify({'error': 'forbidden'}), 403
        
        # Build query
        query = Task.query.filter_by(project_id=project_id)
        
        # Apply filters
        status_filter = request.args.get('status')
        if status_filter:
            query = query.filter_by(status=status_filter)
        
        assignee_filter = request.args.get('assignee')
        if assignee_filter:
            try:
                assignee_uuid = uuid_lib.UUID(assignee_filter)
                query = query.filter_by(assignee_id=assignee_uuid)
            except ValueError:
                return jsonify({'error': 'validation failed', 'fields': {'assignee': 'invalid UUID'}}), 400
        
        tasks = query.all()
        
        return jsonify({
            'tasks': [task.to_dict() for task in tasks]
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching project tasks: {str(e)}")
        return jsonify({'error': 'internal server error'}), 500

@projects_bp.route('/<uuid:project_id>/tasks', methods=['POST'])
@jwt_required()
def create_task(project_id):
    """Create a task in a project"""
    try:
        user_id = get_jwt_identity()
        user_uuid = uuid_lib.UUID(user_id)
        data = request.get_json()
        
        project = Project.query.get(project_id)
        
        if not project:
            return jsonify({'error': 'not found'}), 404
        
        # Must be owner to create tasks
        if project.owner_id != user_uuid:
            return jsonify({'error': 'forbidden'}), 403
        
        # Validation
        errors = {}
        if not data.get('title'):
            errors['title'] = 'is required'
        
        if errors:
            return jsonify({'error': 'validation failed', 'fields': errors}), 400
        
        # Validate status
        valid_statuses = ['todo', 'in_progress', 'done']
        status = data.get('status', 'todo')
        if status not in valid_statuses:
            errors['status'] = f'must be one of: {", ".join(valid_statuses)}'
        
        # Validate priority
        valid_priorities = ['low', 'medium', 'high']
        priority = data.get('priority', 'medium')
        if priority not in valid_priorities:
            errors['priority'] = f'must be one of: {", ".join(valid_priorities)}'
        
        if errors:
            return jsonify({'error': 'validation failed', 'fields': errors}), 400
        
        # Validate assignee if provided
        assignee_id = None
        if data.get('assignee_id'):
            try:
                assignee_id = uuid_lib.UUID(data['assignee_id'])
                if not User.query.get(assignee_id):
                    errors['assignee_id'] = 'user not found'
            except ValueError:
                errors['assignee_id'] = 'invalid UUID'
        
        if errors:
            return jsonify({'error': 'validation failed', 'fields': errors}), 400
        
        # Create task
        from models import TaskStatus, TaskPriority
        from datetime import datetime
        
        task = Task(
            title=data['title'],
            description=data.get('description'),
            status=TaskStatus(status),
            priority=TaskPriority(priority),
            project_id=project_id,
            assignee_id=assignee_id
        )
        
        # Parse due_date if provided
        if data.get('due_date'):
            try:
                task.due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00')).date()
            except ValueError:
                return jsonify({'error': 'validation failed', 'fields': {'due_date': 'invalid date format'}}), 400
        
        db.session.add(task)
        db.session.commit()
        
        logger.info(f"Task created: {task.title} in project {project_id}")
        
        return jsonify(task.to_dict()), 201
        
    except Exception as e:
        logger.error(f"Error creating task: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'internal server error'}), 500
