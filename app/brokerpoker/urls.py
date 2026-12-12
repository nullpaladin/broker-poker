from django.urls import path

from app import views
from app.runs import api

urlpatterns = [
    path("", views.welcome, name="welcome"),
    path("setup/<str:key>/", views.step, name="step"),
    path("summary/", views.summary, name="summary"),
    path("runs/<int:run_id>/", views.run_page, name="run"),
    path("runs/<int:run_id>/done/", views.done, name="done"),
    path("runs/<int:run_id>/shot/<str:slug>/<path:name>", views.screenshot, name="shot"),
    path("runs/<int:run_id>/reminders.ics", views.reminders, name="reminders"),
    path("export/", views.export_profile, name="export"),
    path("import/", views.import_profile, name="import"),
    path("import-env/", views.import_env, name="import_env"),
    path("history/", views.history, name="history"),
    path("chromium/", views.chromium_required, name="chromium"),
    path("dev-reset/", views.dev_reset, name="dev_reset"),
    path("dev/live-demo/", views.dev_live_demo, name="dev_live_demo"),
    path("dev/captcha-demo/", views.dev_captcha_demo, name="dev_captcha_demo"),
    path("api/runs/<int:run_id>/status/", api.RunStatus.as_view()),
    path("api/runs/<int:run_id>/captcha/<int:captcha_id>/answer/", api.CaptchaAnswer.as_view()),
    path("api/runs/<int:run_id>/captcha/<int:captcha_id>/giveup/", api.CaptchaGiveUp.as_view()),
    path("api/runs/<int:run_id>/sites/<int:site_id>/view/", api.SiteView.as_view()),
    path("api/runs/<int:run_id>/sites/<int:site_id>/input/", api.SiteInput.as_view()),
    path("api/runs/<int:run_id>/sites/<int:site_id>/select/", api.SiteSelect.as_view()),
    path("api/runs/<int:run_id>/live/", api.LiveToggle.as_view()),
    path("api/runs/<int:run_id>/sites/<int:site_id>/skip/", api.SiteSkip.as_view()),
    path("api/runs/<int:run_id>/cancel/", api.CancelRun.as_view()),
    path("api/runs/<int:run_id>/abandon/", api.AbandonRun.as_view()),
    path("api/runs/<int:run_id>/pause/", api.PauseRun.as_view()),
    path("api/runs/<int:run_id>/resume/", api.ResumeRun.as_view()),
]
