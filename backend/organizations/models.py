from django.db import models

class Organization(models.Model):
    name= models.CharField(max_length=150, unique= True)
    slug= models.SlugField(max_length= 150, unique= True)
    created_at= models.DateTimeField(auto_now_add= True)
    updated_at= models.DateTimeField(auto_now= True)

    def __str__(self):
        return self.name

class Membership(models.Model):
    ROLE_CHOICES= (
        ('ADMIN', 'Admin'),
        ('MANAGER', 'Manager'),
        ('EMPLOYEE', 'Employee'),
    )
    user= models.ForeignKey('users.User', on_delete= models.CASCADE, related_name= 'memberships',)
    organization= models.ForeignKey(Organization, on_delete= models.CASCADE, related_name= 'memberships',)
    role= models.CharField(max_length= 20, choices= ROLE_CHOICES, default= 'EMPLOYEE',)
    created_at= models.DateTimeField(auto_now_add= True)

    class Meta:
        constraints= [
            models.UniqueConstraint(fields= ['user', 'organization'], name= 'unique_user_organization',)
        ]
    def __str__(self):
        return f"{self.user.email} - {self.organization.name}"