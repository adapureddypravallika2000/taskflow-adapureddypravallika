import os
import sys
import bcrypt
from datetime import datetime, timedelta
from app import app
from database import db
from models import User, Project, Task, TaskStatus, TaskPriority
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_database():
    """Seed the database with initial data"""
    with app.app_context():
        try:
            # Create tables
            db.create_all()
            logger.info("Database tables created")
            
            # Check if seed data already exists
            existing_user = User.query.filter_by(email='test@example.com').first()
            if existing_user:
                logger.info("Seed data already exists, skipping...")
                return
            
            # Create test user
            hashed_password = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt(12))
            test_user = User(
                name='Test User',
                email='test@example.com',
                password=hashed_password.decode('utf-8')
            )
            db.session.add(test_user)
            db.session.flush()  # Get the user ID
            
            logger.info("Created test user: test@example.com")
            
            # Create a second user for task assignment
            hashed_password2 = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt(12))
            user2 = User(
                name='Jane Smith',
                email='jane@example.com',
                password=hashed_password2.decode('utf-8')
            )
            db.session.add(user2)
            db.session.flush()
            
            logger.info("Created second user: jane@example.com")
            
            # Create a project
            project = Project(
                name='Website Redesign',
                description='Complete redesign of company website for Q2 2026',
                owner_id=test_user.id
            )
            db.session.add(project)
            db.session.flush()
            
            logger.info(f"Created project: {project.name}")
            
            # Create tasks
            task1 = Task(
                title='Design homepage mockup',
                description='Create high-fidelity mockups for the new homepage design',
                status=TaskStatus.IN_PROGRESS,
                priority=TaskPriority.HIGH,
                project_id=project.id,
                assignee_id=test_user.id,
                due_date=(datetime.now() + timedelta(days=7)).date()
            )
            
            task2 = Task(
                title='Set up development environment',
                description='Configure local development environment with all necessary tools',
                status=TaskStatus.DONE,
                priority=TaskPriority.MEDIUM,
                project_id=project.id,
                assignee_id=test_user.id,
                due_date=(datetime.now() - timedelta(days=2)).date()
            )
            
            task3 = Task(
                title='Implement responsive navigation',
                description='Build mobile-first responsive navigation component',
                status=TaskStatus.TODO,
                priority=TaskPriority.HIGH,
                project_id=project.id,
                assignee_id=user2.id,
                due_date=(datetime.now() + timedelta(days=14)).date()
            )
            
            db.session.add_all([task1, task2, task3])
            
            # Commit all changes
            db.session.commit()
            
            logger.info("✅ Database seeded successfully!")
            logger.info("Test credentials: test@example.com / password123")
            
        except Exception as e:
            logger.error(f"Error seeding database: {str(e)}")
            db.session.rollback()
            sys.exit(1)

if __name__ == '__main__':
    seed_database()
