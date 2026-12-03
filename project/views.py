import math

from flask import Blueprint, request, render_template, redirect, url_for, flash, session

from project import models
from project.forms import LoginForm

main = Blueprint("main", __name__)

PAGE_SIZE = 10

# Landing page
@main.route("/")
def index():
    return articles()

# Login page
@main.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = models.check_login(form.email.data, form.password.data)

        if user:
            session["user_id"] = user.id
            session["user_name"] = user.username
            session["can_review_articles"] = user.can_review_articles
            session["can_manage_articles"] = user.can_manage_articles
            session["can_manage_users"] = user.can_manage_users
            session["can_view_restricted"] = user.can_view_restricted
            return redirect(url_for("main.index"))

        flash("Invalid email address or password", "danger")

    return render_template("login.html", form=form)

# Logout
@main.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect(url_for("main.index"))

@main.route("/articles")
def articles():
    collectionIds = _none_if_empty(request.args.getlist("col", int))
    metadataIds = _none_if_empty(request.args.getlist("met", int))
    statuses = _none_if_empty(request.args.getlist("status", models.ArticleStatus))
    page = request.args.get("page", 1, int)
    selected_statuses = [s.value for s in statuses or []]

    # Public should be able to view article title/description/etc for all statuses except for Restricted items on the main page. 
    if session.get("user_id") is None:
        allowed = [s for s in models.ArticleStatus if s != models.ArticleStatus.RESTRICTED]
        if statuses is None:
            statuses = allowed
        else:
            statuses = [s for s in statuses if s in allowed] or allowed

    total = models.get_article_count(collectionIds, statuses, metadataIds)
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    page = min(max(page, 1), total_pages)

    articles = models.get_all_articles(collectionIds, statuses, metadataIds, (page - 1) * PAGE_SIZE, PAGE_SIZE)

    return render_template("articles.html",
                           articles=articles,
                           collections=models.get_collections(),
                           metadata=models.get_metadata(),
                           statuses=list(models.ArticleStatus),
                           selected_collections=collectionIds or [],
                           selected_metadata=metadataIds or [],
                           selected_statuses=selected_statuses,
                           metadata_submit=True,
                           page=page,
                           total_pages=total_pages)

def _none_if_empty(list):
    if len(list) == 0:
        return None

    return list