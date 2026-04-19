from django.db import models
from django.utils.translation import gettext_lazy as _


class Event(models.Model):
    """Model representing an event."""
    title = models.CharField(_('Title'), max_length=255)
    description = models.TextField(_('Description'), blank=True, null=True)
    start_date = models.DateTimeField(_('Start Date'))
    end_date = models.DateTimeField(_('End Date'), blank=True, null=True)
    location = models.CharField(_('Location'), max_length=255, blank=True, null=True)
    user_id = models.BigIntegerField(_('User ID'))  # Direct reference to user.id
    created_at = models.DateTimeField(_('Created At'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated At'), auto_now=True)
    
    # Optional fields - can be added based on your needs
    is_public = models.BooleanField(_('Public Event'), default=False)
    reminder_minutes = models.IntegerField(_('Reminder (minutes)'), blank=True, null=True)
    color = models.CharField(_('Event Color'), max_length=20, blank=True, null=True)

    class Meta:
        verbose_name = _('Event')
        verbose_name_plural = _('Events')
        ordering = ['-start_date']
        db_table = 'events'  # Explicit table name to match your DB naming scheme

    def __str__(self):
        return self.title