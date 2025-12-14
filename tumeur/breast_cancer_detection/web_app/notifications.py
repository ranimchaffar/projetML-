"""
Système de notifications et rappels
Gère les notifications, alertes et rappels pour les utilisateurs
"""

from database import db, Notification, User, ScreeningSchedule, PatientRecord
from datetime import datetime, timedelta
from typing import List, Dict
import json

class NotificationService:
    """Service de gestion des notifications"""
    
    def create_notification(self, user_id: int, title: str, message: str, 
                          notification_type: str = 'info', priority: str = 'medium',
                          scheduled_for: datetime = None, action_url: str = None,
                          action_text: str = None) -> Notification:
        """Créer une nouvelle notification"""
        notification = Notification(
            user_id=user_id,
            title=title,
            message=message,
            type=notification_type,
            priority=priority,
            scheduled_for=scheduled_for or datetime.utcnow(),
            action_url=action_url,
            action_text=action_text
        )
        
        db.session.add(notification)
        db.session.commit()
        return notification
    
    def get_user_notifications(self, user_id: int, unread_only: bool = False, 
                              limit: int = 50) -> List[Notification]:
        """Récupérer les notifications d'un utilisateur"""
        query = Notification.query.filter_by(user_id=user_id)
        
        if unread_only:
            query = query.filter_by(is_read=False)
        
        return query.order_by(Notification.created_at.desc()).limit(limit).all()
    
    def mark_as_read(self, notification_id: int, user_id: int) -> bool:
        """Marquer une notification comme lue"""
        notification = Notification.query.filter_by(
            id=notification_id, 
            user_id=user_id
        ).first()
        
        if notification:
            notification.mark_as_read()
            db.session.commit()
            return True
        return False
    
    def mark_all_as_read(self, user_id: int) -> int:
        """Marquer toutes les notifications comme lues"""
        count = Notification.query.filter_by(
            user_id=user_id,
            is_read=False
        ).update({'is_read': True, 'read_at': datetime.utcnow()})
        
        db.session.commit()
        return count
    
    def delete_notification(self, notification_id: int, user_id: int) -> bool:
        """Supprimer une notification"""
        notification = Notification.query.filter_by(
            id=notification_id,
            user_id=user_id
        ).first()
        
        if notification:
            db.session.delete(notification)
            db.session.commit()
            return True
        return False
    
    def create_screening_reminder(self, user_id: int, days_before: int = 7) -> Notification:
        """Créer un rappel pour un dépistage à venir"""
        schedule = ScreeningSchedule.query.filter_by(
            user_id=user_id,
            is_completed=False
        ).order_by(ScreeningSchedule.next_screening.asc()).first()
        
        if not schedule:
            return None
        
        reminder_date = schedule.next_screening - timedelta(days=days_before)
        
        if reminder_date <= datetime.utcnow():
            # Le dépistage est déjà dû ou proche
            return self.create_notification(
                user_id=user_id,
                title='⚠️ Dépistage à planifier',
                message=f'Votre dépistage ({schedule.screening_type}) est prévu pour le {schedule.next_screening.strftime("%d/%m/%Y")}. Pensez à prendre rendez-vous.',
                notification_type='screening',
                priority='high',
                action_url='/patient',
                action_text='Voir mon calendrier'
            )
        else:
            # Rappel à l'avance
            return self.create_notification(
                user_id=user_id,
                title='📅 Rappel de dépistage',
                message=f'Votre dépistage ({schedule.screening_type}) est prévu dans {days_before} jours ({schedule.next_screening.strftime("%d/%m/%Y")}).',
                notification_type='reminder',
                priority='medium',
                scheduled_for=reminder_date,
                action_url='/patient',
                action_text='Voir détails'
            )
    
    def create_goal_reminder(self, user_id: int) -> List[Notification]:
        """Créer des rappels pour les objectifs d'amélioration"""
        from database import ImprovementGoal
        
        goals = ImprovementGoal.query.filter_by(
            user_id=user_id,
            is_completed=False
        ).all()
        
        notifications = []
        for goal in goals:
            if goal.target_date <= datetime.utcnow() + timedelta(days=7):
                # Objectif approchant
                progress = goal.progress_percentage
                notifications.append(self.create_notification(
                    user_id=user_id,
                    title=f'🎯 Objectif: {goal.title}',
                    message=f'Votre objectif est à {progress:.0f}% de complétion. Date cible: {goal.target_date.strftime("%d/%m/%Y")}',
                    notification_type='reminder',
                    priority='medium',
                    action_url='/patient',
                    action_text='Voir mes objectifs'
                ))
        
        return notifications
    
    def create_risk_alert(self, user_id: int, risk_level: str, risk_score: float) -> Notification:
        """Créer une alerte si le risque est élevé"""
        if risk_level == 'Élevé' and risk_score > 70:
            return self.create_notification(
                user_id=user_id,
                title='🚨 Risque élevé détecté',
                message=f'Votre score de risque est de {risk_score:.1f} (niveau élevé). Consultez votre médecin et suivez les recommandations prioritaires.',
                notification_type='alert',
                priority='high',
                action_url='/patient',
                action_text='Voir mes recommandations'
            )
        return None
    
    def check_and_create_reminders(self):
        """Vérifier et créer les rappels automatiques pour tous les utilisateurs"""
        users = User.query.filter_by(is_active=True, role='patient').all()
        
        reminders_created = 0
        for user in users:
            # Rappels de dépistage
            self.create_screening_reminder(user.id)
            
            # Rappels d'objectifs
            self.create_goal_reminder(user.id)
            
            reminders_created += 1
        
        return reminders_created
    
    def get_notification_stats(self, user_id: int) -> Dict:
        """Obtenir les statistiques des notifications"""
        total = Notification.query.filter_by(user_id=user_id).count()
        unread = Notification.query.filter_by(user_id=user_id, is_read=False).count()
        high_priority = Notification.query.filter_by(
            user_id=user_id,
            is_read=False,
            priority='high'
        ).count()
        
        return {
            'total': total,
            'unread': unread,
            'high_priority': high_priority,
            'read': total - unread
        }

# Instance globale
notification_service = NotificationService()


