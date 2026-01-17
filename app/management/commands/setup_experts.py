from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from app.models import Submission


class Command(BaseCommand):
    help = 'Create Hair Expert group and set up permissions'

    def handle(self, *args, **kwargs):
        # Create Hair Expert group
        expert_group, created = Group.objects.get_or_create(name='Hair Expert')
        
        if created:
            self.stdout.write(self.style.SUCCESS('Created "Hair Expert" group'))
        else:
            self.stdout.write(self.style.WARNING('"Hair Expert" group already exists'))
        
        # Get content type for Submission model
        submission_ct = ContentType.objects.get_for_model(Submission)
        
        # Get permissions for Submission
        permissions = Permission.objects.filter(content_type=submission_ct)
        
        # Add all submission permissions to expert group
        for perm in permissions:
            expert_group.permissions.add(perm)
            self.stdout.write(f'  Added permission: {perm.codename}')
        
        self.stdout.write(self.style.SUCCESS('\nHair Expert group setup complete!'))
        self.stdout.write('\nTo make a user an expert, run:')
        self.stdout.write('  python manage.py shell')
        self.stdout.write('  >>> from django.contrib.auth.models import User, Group')
        self.stdout.write('  >>> user = User.objects.get(username="USERNAME")')
        self.stdout.write('  >>> expert_group = Group.objects.get(name="Hair Expert")')
        self.stdout.write('  >>> user.groups.add(expert_group)')
