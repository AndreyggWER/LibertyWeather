from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    """Extended user profile model"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username} Profile'

class Post(models.Model):
    """Post model for user content"""
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='post_images/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    likes_count = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f'Post {self.id} by {self.author.username}'

class Comment(models.Model):
    """Comment model for post comments"""
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Comment by {self.author.username} on {self.post.id}'

class Like(models.Model):
    """Like model for post likes"""
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('post', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} likes {self.post.id}'

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create a user profile when a new user signs up"""
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=Like)
@receiver(post_save, sender=Comment)
def update_post_counts(sender, instance, created, **kwargs):
    """Update post's like and comment counts"""
    if created:
        if isinstance(instance, Like):
            instance.post.likes_count = instance.post.likes.count()
            instance.post.save()
        elif isinstance(instance, Comment):
            instance.post.comments_count = instance.post.comments.count()
            instance.post.save()

@receiver(models.signals.post_delete, sender=Like)
@receiver(models.signals.post_delete, sender=Comment)
def update_post_counts_on_delete(sender, instance, **kwargs):
    """Update post's like and comment counts when a like or comment is deleted"""
    if isinstance(instance, Like):
        instance.post.likes_count = instance.post.likes.count()
        instance.post.save()
    elif isinstance(instance, Comment):
        instance.post.comments_count = instance.post.comments.count()
        instance.post.save()
