from django.db import models


class ProjectQuerySet(models.QuerySet):
    def for_organization(self, organization):
        return self.filter(organization = organization)

class Project(models.Model):
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete = models.CASCADE,
        related_name = 'projects'
        )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = ProjectQuerySet.as_manager()

    class Meta:
        constraints= [models.UniqueConstraint(
            fields= ['organization', 'name'],
            name= 'unique_project_name_per_organization',
        )
    ]

    def __str__(self):
        return self.name
