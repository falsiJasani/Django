from datetime import timedelta

from django.utils import timezone

from django.db import models
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager

# Create your models here.


class TimeAt(models.Model):
    """
    Abstract base model that provides:
    - createdAt
    - updatedAt
    - Soft Delete: isDeleted + deletedAt
    """

    createdAt = models.DateTimeField(auto_now_add=True, editable=False)
    updatedAt = models.DateTimeField(auto_now=True, editable=False)

    # Soft Delete fields
    isDeleted = models.BooleanField(default=False, editable=False)
    deletedAt = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        abstract = True

    # Optional: Helper method to soft delete
    def soft_delete(self):
        """Mark the record as deleted without actually removing it from database"""
        self.isDeleted = True
        self.deletedAt = timezone.now()
        self.save()

    # Optional: Helper method to restore
    def restore(self):
        """Restore a soft-deleted record"""
        self.isDeleted = False
        self.deletedAt = None
        self.save()


class UserManager(BaseUserManager):
    """
    Custom manager for User model with user and superuser creation methods.
    """

    def create_user(self, email, username, password=None):
        """
        Create and return a regular user with the given email and password.
        """
        if not email:
            raise ValueError("Users must have an email address")

        user = self.model(email=self.normalize_email(email), username=username)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username=None, password=None):
        """
        Create and return a superuser with the given email and password.
        """
        user = self.create_user(email, username, password=password)
        user.is_superuser = True
        user.is_staff = True
        user.is_verified = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, TimeAt):
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=256, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    image = models.ImageField(upload_to="user", null=True, blank=True)

    # Status Management
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()

    def __str__(self):
        return "{}-{}".format(self.pk, self.email)

    def has_perm(self, perm, obj=None):
        """
        Always returns True. Used for permission checks.
        """
        return True

    def has_module_perms(self, app_label):
        """
        Always returns True. Used for module permission checks.
        """
        return True


class OTPPurpose(models.TextChoices):
    REGISTRATION = "registration", "Registration"
    FORGOT_PASSWORD = "forgot_password", "Forgot Password"


class OTPUserRole(models.TextChoices):
    ADMIN = "admin", "Admin"
    USER = "user", "User"


def get_expiry_time():
    return timezone.now() + timedelta(minutes=10)


class OTPMaster(TimeAt, models.Model):
    email = models.EmailField(db_index=True)
    otp_code = models.CharField(max_length=6)
    generated_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(default=get_expiry_time)
    is_used = models.BooleanField(default=False)
    attempts = models.IntegerField(default=0)
    role = models.CharField(
        max_length=10, choices=OTPUserRole.choices, default=OTPUserRole.USER
    )
    purpose = models.CharField(
        max_length=20, choices=OTPPurpose.choices, default=OTPPurpose.REGISTRATION
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    class Meta:
        ordering = ["-generated_at"]
