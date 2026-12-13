from django.db import models


class ScraperRun(models.Model):
    STATUS = [
        ("pending", "Pending"),
        ("running", "Running"),
        ("paused", "Paused"),
        ("complete", "Complete"),
        ("cancelled", "Cancelled"),
    ]
    status = models.CharField(max_length=12, choices=STATUS, default="pending")
    dry_run = models.BooleanField(default=True)
    delete_enabled = models.BooleanField(default=False)
    rights = models.JSONField(default=list)
    captcha_mode = models.CharField(max_length=10, default="solve")
    only_slugs = models.JSONField(null=True, blank=True)  # developer filter
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    cancel_requested = models.BooleanField(default=False)
    pause_requested = models.BooleanField(default=False)
    pause_note = models.CharField(max_length=500, blank=True, default="")  # why the app paused the run itself
    debug_solve = models.BooleanField(
        default=True
    )  # debug runs: a human step (CAPTCHA) is solved in the live view; off = watch only
    show_scraper = models.BooleanField(default=False)  # debug: run every site with the live viewport


class SiteRunStatus(models.Model):
    STATUS = [
        ("pending", "Pending"),
        ("in_progress", "In progress"),
        ("waiting_captcha", "Waiting on you"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("skipped", "Skipped"),
    ]
    run = models.ForeignKey(ScraperRun, related_name="sites", on_delete=models.CASCADE)
    slug = models.CharField(max_length=120)
    display_name = models.CharField(max_length=255)
    order = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS, default="pending")
    needs_human = models.BooleanField(default=False)
    selected = models.BooleanField(default=True)  # False: the user left it out; it stays pending until the run ends
    skip_requested = models.BooleanField(default=False)  # debug: the user asked to drop the scraper that is running
    duplicate = models.BooleanField(default=False)  # already sent in an earlier real run (anti-duplicate ledger)
    note = models.TextField(blank=True)
    warnings = models.IntegerField(default=0)
    fields_available = models.JSONField(default=list)
    rights_used = models.JSONField(default=list)
    screenshots = models.JSONField(default=list)  # file names inside the site's run dir
    log_tail = models.TextField(blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]
        unique_together = ("run", "slug")


class CaptchaSession(models.Model):
    """One row per pause (input()) a scraper hits."""

    site_run = models.ForeignKey(SiteRunStatus, related_name="captchas", on_delete=models.CASCADE)
    kind = models.CharField(max_length=10, default="continue")  # continue | text
    prompt = models.TextField(blank=True)
    status = models.CharField(max_length=10, default="waiting")  # waiting | answered | gave_up | timed_out | cancelled
    answer = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
